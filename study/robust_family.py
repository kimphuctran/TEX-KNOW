"""Exact or interval marginal sensitivity for knitting panel acquisition."""
import argparse
import csv
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

OUT = Path(__file__).resolve().parent / 'results'
TOL = 1e-8


def _lp(c, A, b, E, f, bounds=(0, None)):
    result = linprog(c, A_ub=A, b_ub=b, A_eq=E, b_eq=f, bounds=bounds,
                     method='highs', options={'primal_feasibility_tolerance': 1e-9,
                                              'dual_feasibility_tolerance': 1e-9})
    if not result.success:
        raise ArithmeticError(result.message)
    return result


def _matrix(rows, width):
    i, j, v = [], [], []
    for row, terms in enumerate(rows):
        for col, val in terms:
            if val:
                i.append(row)
                j.append(col)
                v.append(val)
    return coo_matrix((v, (i, j)), shape=(len(rows), width)).tocsr()


def _histories(sizes, costs, budget, prereq):
    # A tuple records each outcome or -1 if unpurchased. Every edge increases
    # the number purchased, so discovery in breadth-first order is topological.
    root = (-1,) * len(sizes)
    states, index, edges = [root], {root: 0}, []
    for s in states:
        mask = sum(1 << i for i, a in enumerate(s) if a != -1)
        spent = sum(c for a, c in zip(s, costs) if a != -1)
        choices = {}
        for i, size in enumerate(sizes):
            if s[i] != -1 or spent + costs[i] > budget or mask & prereq[i] != prereq[i]:
                continue
            children = []
            for v in range(size):
                t = s[:i] + (v,) + s[i+1:]
                if t not in index:
                    index[t] = len(states)
                    states.append(t)
                children.append(index[t])
            choices[i] = children
        edges.append(choices)
    return states, edges


def solve(prior, lower, upper, costs, budget, price, refs, ref_costs,
          tau, epsilon=None, prereq=None):
    """Minimise the largest worst-case violation over randomised legal trees.

    lower[i], upper[i] have shape (k, m_i) for class-conditional probabilities.
    refs and ref_costs have one row per reference and one column per full
    message vector in lexicographic order (last coordinate varies fastest).
    Costs, reference spend and budget use the same units. Prefer integer credits.
    prereq[i] contains the bit mask required before panel i can be acquired.
    tau and epsilon can be scalars or vectors, one entry per reference. None
    omits that type of obligation. The returned action vectors at reachable
    observation states list stop labels 0,...,k-1, then panel indices 0,...,n-1.
    """
    p = np.asarray(prior, dtype=float)
    k, n = len(p), len(costs)
    if p.ndim != 1 or not k or np.any(p < 0) or not np.isclose(p.sum(), 1, atol=1e-10, rtol=0):
        raise ValueError('Expected a probability vector')
    if not n or len(lower) != n or len(upper) != n:
        raise ValueError('Expected one band pair per panel')
    if min(costs) <= 0 or budget < 0 or price < 0 or not np.isfinite([*costs, budget, price]).all():
        raise ValueError('Invalid costs, budget or price')
    prereq = (0,) * n if prereq is None else tuple(prereq)
    if len(prereq) != n or any(not 0 <= b < 2**n for b in prereq):
        raise ValueError('Invalid prerequisite masks')
    lo, hi = [[np.asarray(m, dtype=float) for m in bands] for bands in (lower, upper)]
    for a, b in zip(lo, hi):
        if (a.ndim != 2 or a.shape[0] != k or a.shape != b.shape
                or not ((0 <= a) & (a <= b) & (b <= 1)).all()
                or (a.sum(1) > 1+1e-12).any() or (b.sum(1) < 1-1e-12).any()):
            raise ValueError('Invalid categorical marginal bands')
    sizes = [a.shape[1] for a in lo]
    X = np.array(list(product(*(range(m) for m in sizes))))
    d = len(X)
    R, C = np.asarray(refs), np.asarray(ref_costs, dtype=float)
    if (R.ndim != 2 or R.shape[1] != d or C.shape != R.shape or not len(R)
            or not np.isin(R, np.arange(k)).all() or not np.isfinite(C).all() or (C < 0).any()):
        raise ValueError('Expected labels and spend for every reference and message vector')
    obligations = []
    for kind, threshold in [('harm', tau), ('excess', epsilon)]:
        if threshold is not None:
            for j, t in enumerate(np.broadcast_to(threshold, (len(R),))):
                if not np.isfinite(t):
                    raise ValueError('Nonfinite threshold')
                obligations.append((kind, j, float(t)))
    if not obligations:
        raise ValueError('At least one obligation is required')
    L = len(obligations)
    S, edges = _histories(sizes, costs, budget, prereq)
    # Variables are weights, scaled joint masses q[l,h,x], free values v[s].
    q = np.arange(L*k*d).reshape(L, k, d) + L
    start = L + q.size
    width = start + len(S)
    c = np.zeros(width)
    c[start] = -1
    eq = [[(l, 1) for l in range(L)]]
    ub = []
    offset = np.empty((L, k, d))
    stop = np.empty((L, k, d, k))
    excess = np.zeros(L, dtype=bool)
    error = (np.arange(k)[:, None, None] != np.arange(k)[None, None, :]).astype(float)
    for l, (kind, j, t) in enumerate(obligations):
        correct = np.arange(k)[:, None] == R[j]
        excess[l] = kind == 'excess'
        if excess[l]:
            stop[l] = error
            offset[l] = t - (~correct).astype(float) - price*C[j]
        else:
            stop[l] = correct[:, :, None]*error
            offset[l] = -t
        c[q[l]] = -offset[l]
        for h in range(k):
            eq.append([(l, -p[h])] + [(z, 1) for z in q[l, h]])
            for i, size in enumerate(sizes):
                for a in range(size):
                    cols = q[l, h, X[:, i] == a]
                    ub.append([(l, -p[h]*hi[i][h, a])] + [(z, 1) for z in cols])
                    ub.append([(l, p[h]*lo[i][h, a])] + [(z, -1) for z in cols])
    # Each stop bound integrates over all completions of the current
    # observation. Acquisition costs apply only to excess-loss obligations.
    first = len(ub)
    owners, match = [], []
    for s, state in enumerate(S):
        ids = np.flatnonzero(((X == state) | (np.array(state) == -1)).all(axis=1))
        match.append(ids)
        for a in range(k):
            ub.append([(start+s, 1)] + list(zip(q[:, :, ids].ravel(),
                                                -stop[:, :, ids, a].ravel())))
            owners.append((s, a))
        for i, children in edges[s].items():
            terms = [(start+s, 1)] + [(start+t, -1) for t in children]
            terms += [(z, -price*costs[i]) for z in q[excess][:, :, ids].ravel()]
            ub.append(terms)
            owners.append((s, k+i))
    A, E = _matrix(ub, width), _matrix(eq, width)
    rhs = np.r_[1., np.zeros(len(eq)-1)]
    res = _lp(c, A, np.zeros(len(ub)), E, rhs,
              [(0, None)]*start + [(None, None)]*len(S))
    value = -res.fun
    # The dual Bellman multipliers form a realisation plan. Each child
    # receives the whole parent action weight, not a posterior probability.
    flow = np.zeros((len(S), k+n))
    for (s, a), v in zip(owners, -res.ineqlin.marginals[first:]):
        flow[s, a] = max(v, 0)
    reach = np.zeros(len(S))
    reach[0] = 1
    actions = {}
    decision = np.zeros((d, k))
    spend = np.zeros(d)
    for s, state in enumerate(S):
        mass = flow[s].sum()
        if mass:
            actions[state] = flow[s] / mass
        decision[match[s]] += flow[s, :k]
        for i, children in edges[s].items():
            reach[children] += flow[s, k+i]
            spend[match[s]] += costs[i] * flow[s, k+i]
    residual = max(np.abs(E @ res.x - rhs).max(), (A @ res.x).max(),
                   -res.x[:start].min(), abs(flow.sum(1)-reach).max(),
                   abs(decision.sum(1)-1).max(), (spend-budget).max())
    # Independent separation for the recovered policy. With only conditional
    # singleton bands, Nature's optimisation decomposes by class.
    onehot = np.vstack([np.eye(m)[X[:, i]].T for i, m in enumerate(sizes)])
    lower_h, upper_h = np.hstack(lo), np.hstack(hi)
    worst = []
    for l in range(L):
        payoff = offset[l] + np.einsum('hxa,xa->hx', stop[l], decision)
        if excess[l]:
            payoff += price*spend
        total = 0.
        for h in range(k):
            adv = _lp(-payoff[h], np.vstack([onehot, -onehot]),
                      np.r_[upper_h[h], -lower_h[h]], np.ones((1, d)), [1])
            total -= p[h]*adv.fun
        worst.append(total)
    residual = max(residual, abs(max(worst)-value))
    if residual > TOL:
        raise ArithmeticError(f'Policy, adversary or feasibility residual {residual}')
    return dict(value=value, obligations=obligations, weights=res.x[:L],
                sublaws=res.x[q], actions=actions, worst=np.array(worst),
                residual=residual, states=len(S), variables=width,
                inequalities=len(ub), equalities=len(eq))


def knit():
    """Discard all but singleton bands of the smoothed July planning law."""
    from counterfactual import inputs
    from frontier import NAMES, masses
    data, messages, _, july, _, _, refs, graph = inputs()
    counts = masses(messages, data['y'], july, smooth=True)
    law = counts / counts.sum()
    p = law.sum(0)
    k, n = len(p), len(graph.cost)
    X = np.array(list(product(range(k), repeat=n)))
    marg = [(law.T @ np.eye(k)[X[:, i]]) / p[:, None] for i in range(n)]
    labels = np.stack([refs[j][0].ravel() for j in NAMES])
    spend = np.stack([refs[j][1].ravel() for j in NAMES])
    costs = np.asarray(graph.cost) / sum(graph.cost)
    previous = {}
    for width in (0., .01, .02, .05):
        lo = [np.maximum(a-width, 0) for a in marg]
        hi = [np.minimum(a+width, 1) for a in marg]
        for mode, eps in [('harm', None), ('combined', 0.)]:
            sol = solve(p, lo, hi, costs, graph.cap, graph.price, labels,
                        spend, graph.tau, eps, graph.bits)
            if sol['value'] < previous.get(mode, -np.inf) - TOL:
                raise ArithmeticError('Relaxing bands reduced the minimax value')
            previous[mode] = sol['value']
            yield dict(law='July_smoothed', references='+'.join(NAMES), width=width,
                       mode=mode, cap=graph.cap, price=graph.price, tau=graph.tau,
                       epsilon=eps, violation=sol['value'],
                       harm_floor=sol['value']+graph.tau if eps is None else None,
                       states=sol['states'], variables=sol['variables'], residual=sol['residual'])


if __name__ == '__main__':
    rows=list(knit())
    with (OUT/'robust_family_knit.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print("Maximum knitting residual",max(row['residual'] for row in rows))
