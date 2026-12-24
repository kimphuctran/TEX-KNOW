"""Fit robust sequential policies on July and replay them without refitting.

Run python study/transfer_dro.py from any directory. Requires only NumPy,
SciPy, and the published frontier_inputs.json, frontier_rules.json and
frontier_transport.csv under study/results. No record-level inputs required.

Each policy first minimises worst per-reference harm under the training
ambiguity set. Among minimisers, it minimises fitted expected error plus
0.10 times expected spend. A separate frontier relaxes the harm bound.
The union experiment charges a lost correct decision once if at least
one reference was correct. Holdout labels are used only for evaluation.
"""
from pathlib import Path
from itertools import product, combinations
import csv
import json

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import (csr_matrix as sparse, eye, block_diag, vstack,
                          hstack, diags)


OUT = Path(__file__).resolve().parent / 'results'
X = np.asarray(list(product(range(3), repeat=4)))    # machine, construction, yarn, stitch
D, K = len(X), 3
N = D * K                                            # order (tuple, class)
PRICE = .10
TOL = 1.e-7
SLACK = 1.e-10                                       # stage-2 numerical tolerance
PRIOR = np.tile(np.eye(K), (1, D))
SETS = [(i,) for i in range(4)] + list(combinations(range(4), 2))


def solve(c, A, b, E, f, bounds=(0, None)):
    res = linprog(c, A_ub=A, b_ub=b, A_eq=E, b_eq=f, bounds=bounds,
                  method='highs-ds', options={'primal_feasibility_tolerance': 1.e-9,
                                              'dual_feasibility_tolerance': 1.e-9})
    if not res.success:
        raise ArithmeticError(res.message)
    return res


def write_csv(name, rows):
    with (OUT / ('dro_' + name + '.csv')).open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def prior(law):
    return law.sum(axis=0)


def conditional(law, S):
    # Joint symbols in lexicographic order, one row per class.
    onehot = np.eye(K**len(S))[np.ravel_multi_index(X[:, S].T, (K,)*len(S))]
    return law.T @ onehot / prior(law)[:, None]


def shifts(source, target):
    gaps = [np.max(abs(conditional(source, s) - conditional(target, s))) for s in SETS]
    return dict(prior_tv=abs(prior(source)-prior(target)).sum()/2,
                single_sup=max(gaps[:4]), pair_sup=max(gaps[4:]),
                joint_tv=abs(source-target).sum()/2)


class Ambiguity:
    """z >= 0, A z <= b, E z = f with the first 243 entries the joint law.

    The conditional inequalities are homogeneous: centre +/- width times
    the variable class mass. Thus prior changes preserve the specified
    precision of conditional information. All pair constraints apply to a
    single table and include the singleton bands explicitly.
    """
    def __init__(self, base, kind, width=0., radius=0.):
        self.kind, self.width, self.radius = kind, width, radius
        self.base = base
        p = prior(base)
        self.A = sparse((0, N))
        self.b = np.zeros(0)
        if kind == 'known':
            self.E, self.f = eye(N, format='csr'), base.ravel()
        elif kind == 'joint':
            self.E, self.f = sparse(np.ones((1, N))), np.ones(1)
            self.add_tv(eye(N), base.ravel(), radius)
        else:
            assert kind in ('single', 'pair')
            eq, f = ([np.ones(N)], [1.]) if radius else (list(PRIOR), list(p))
            ub = []
            for fields in (SETS if kind == 'pair' else SETS[:4]):
                probs = conditional(base, fields)
                # With exact margins the last symbol is implied by the others.
                for code in product(range(K if width else K-1), repeat=len(fields)):
                    match = np.repeat((X[:, fields] == code).all(1), K)
                    idx = np.ravel_multi_index(code, (K,)*len(fields))
                    for h in range(K):
                        anchor = probs[h, idx]
                        row = PRIOR[h] * (match - anchor)
                        if width:
                            ub.extend([row-width*PRIOR[h], -row-width*PRIOR[h]])
                        else:
                            eq.append(row)
                            f.append(0.)
            self.E, self.f = sparse(eq), np.asarray(f)
            if ub:
                self.A, self.b = sparse(ub), np.zeros(len(ub))
            if radius:
                self.add_tv(sparse(PRIOR), p, radius)
        assert self.contains(base)
        self.B = vstack((self.E, self.A), format='csr')
        self.rhs = np.r_[self.f, self.b]
        self.bounds = [(None, None)]*len(self.f) + [(0, None)]*len(self.b)

    def add_tv(self, project, centre, radius):
        # TV equals the total positive mass change for unit-mass tables.
        dim = len(centre)
        self.E = hstack([self.E, sparse((len(self.f), dim))], format='csr')
        self.A = vstack([hstack([self.A, sparse((len(self.b), dim))]),
                         hstack([project, -eye(dim)]),
                         hstack([sparse((1, N)), sparse(np.ones((1, dim)))])], format='csr')
        self.b = np.r_[self.b, centre, radius]

    def contains(self, law):
        z = law.ravel()
        if self.radius:
            delta = (law-self.base) if self.kind == 'joint' else prior(law)-prior(self.base)
            z = np.r_[z, np.maximum(delta.ravel(), 0)]
        return bool(np.min(z) >= -TOL and np.max(self.A@z-self.b, initial=0.) <= TOL
                    and np.max(abs(self.E@z-self.f)) <= TOL)

    def support(self, reward):
        # Solve the primal adversary independently of the policy LP.
        reward = np.r_[reward.ravel(), np.zeros(self.E.shape[1]-N)]
        return -solve(-reward, self.A, self.b, self.E, self.f).fun


def expand(state, i, symbol):
    return state[:i]+(int(symbol),)+state[i+1:]


def can_buy(state, i):
    return 0 <= i < 4 and state[i] == -1 and (i != 2 or state[1] >= 0)


def replay(rules):
    """Traverse each of the 81 tuples, integrating all randomised branches."""
    tree = {tuple(s): opts for s, opts in rules}
    prob, cost = np.zeros((D, K)), np.zeros(D)
    for r, x in enumerate(X):
        todo = [((-1,)*4, 1.)]
        while todo:
            s, q = todo.pop()
            assert abs(sum(v for _, v in tree[s])-1) < TOL
            for code, v in tree[s]:
                assert v > 0
                if code < 0:
                    assert 0 <= -code-1 < K
                    prob[r, -code-1] += q*v
                else:
                    assert can_buy(s, code)
                    cost[r] += q*v/4
                    todo.append((expand(s, code, x[code]), q*v))
    assert np.max(abs(prob.sum(1)-1)) < TOL and max(cost) <= 1+TOL
    return prob, cost


class Flow:
    """Policy realisation variables q, with E q=f, terminal label T q, cost C q."""
    def __init__(self, base):
        states = [s for s in product(range(-1, K), repeat=4) if s[2] == -1 or s[1] >= 0]
        ids = {s:i for i, s in enumerate(states)}
        actions = [(s, a) for s in states for a in range(-K, 4)
                   if a < 0 or can_buy(s, a)]
        L = len(actions)
        E, T, C = np.zeros((len(states), L)), np.zeros((N, L)), np.zeros((D, L))
        for j, (s, a) in enumerate(actions):
            E[ids[s], j] = 1
            matches = np.flatnonzero(((np.asarray(s)==-1) | (X==s)).all(1))
            if a < 0:
                T[K*matches-a-1, j] = 1
            else:
                C[matches, j] = .25
                for z in range(K):
                    E[ids[expand(s, a, z)], j] = -1
        self.actions = actions
        self.E, self.f = sparse(E), np.r_[1., np.zeros(len(states)-1)]
        self.T, self.C = sparse(T), sparse(C)
        self.J = -base.ravel()@self.T + PRICE*base.sum(1)@self.C  # constant 1 omitted
        assert E.shape == (208, 792)

    def decode(self, q):
        assert np.min(q) >= -TOL and max(abs(self.E@q-self.f)) < TOL
        actions = {}
        for (s, a), v in zip(self.actions, q):
            if v > 1.e-11:
                actions.setdefault(s, []).append((a, v))
        rules = []
        for s, opts in actions.items():
            total = sum(v for _, v in opts)
            rules.append([list(s), [[a, float(v/total)] for a,v in opts]])
        prob, cost = replay(rules)
        assert max(abs(prob.ravel()-self.T@q)) < TOL
        assert max(abs(cost-self.C@q)) < TOL
        return rules

    def penalised(self, base, masks, gamma):
        # Average (not max) empirical negative-flip penalty.
        score = self.J - gamma * (base * masks.mean(0)).ravel() @ self.T
        return self.decode(solve(score*1000, None, None, self.E, self.f).x)


class Robust:
    """For each reference j use the dual of its adverse-law problem.

    Write the harm reward as d_j - D_j q. The constraints are
    B' y_j >= d_j - D_j q (zero padded for auxiliary variables) and
    rhs' y_j <= t. Variables from equality rows of B are free.
    """
    def __init__(self, flow, masks, ambiguity):
        self.flow = flow
        a = ambiguity
        M, L = len(masks), len(flow.J)
        pad = a.B.shape[1]-N
        F = vstack([vstack([diags(r.ravel()) @ flow.T, sparse((pad, L))])
                    for r in masks])
        self.A = vstack([hstack([-F, -block_diag([a.B.T]*M), sparse((F.shape[0], 1))]),
                         hstack([sparse((M, L)), block_diag([sparse(a.rhs)]*M),
                                 sparse(-np.ones((M, 1)))])], format='csr')
        self.b = np.r_[np.pad(masks.reshape(M,N), ((0,0),(0,pad))).ravel()*-1., np.zeros(M)]
        self.E = hstack([flow.E, sparse((len(flow.f), self.A.shape[1]-L))], format='csr')
        self.bounds = [(0,None)]*L + a.bounds*M + [(0.,1.)]
        self.J = np.zeros(self.A.shape[1])
        self.J[:L] = flow.J
        c = np.zeros(self.A.shape[1])
        c[-1] = 1.
        self.floor = solve(c, self.A, self.b, self.E, flow.f, self.bounds).fun

    def target(self, upper):
        bounds = self.bounds[:-1]+[(0., min(1., upper + SLACK))]
        opt = solve(self.J*1000, self.A, self.b, self.E, self.flow.f, bounds)
        return self.flow.decode(opt.x[:len(self.flow.J)])


def metrics(law, decision, masks, fees):
    p, c = decision
    e = (law*(1-p)).sum()
    s = law.sum(1) @ c
    h = (masks * law * (1-p)).sum((1, 2))
    union = (masks.max(0)*law*(1-p)).sum()
    refJ = (law*(1-masks)).sum((1, 2)) + PRICE * fees @ law.sum(1)
    return dict(error=e, spend=s, J=e+PRICE*s, excess=e+PRICE*s-min(refJ),
                worst=max(h), union=union, G1=h[0], L0=h[1], P0=h[2])


def adverse(a, decision, masks):
    prob, _ = decision
    return max(a.support(r*(1-prob)) for r in masks)


def decomposition(source, holdout, masks):
    # Exact accounting, deterministic minus randomised, both fitted at 3%.
    frozen = json.loads((OUT/'frontier_rules.json').read_text())
    pm, cm = replay(frozen['mixed_0.03'])
    pd, cd = replay(frozen['pure_0.03'])
    # Telescoping: change frequency of the tuple, then its conditional labels.
    middle = source * (holdout.sum(1)/source.sum(1))[:,None]
    data = {}
    for j in range(len(masks)):
        data[['G1','L0','P0'][j]] = masks[j]*(pm-pd)
    data['error'] = pm-pd
    data['priced_spend'] = np.broadcast_to(PRICE*(cd-cm)[:,None], source.shape)
    data['J'] = data['error']+data['priced_spend']
    details = []
    for i, x in enumerate(X):
        for name, loss in data.items():
            a = source[i] @ loss[i]
            b = middle[i] @ loss[i]
            c = holdout[i] @ loss[i]
            details.append(dict(metric=name, tuple_id=i, messages=''.join(map(str,x)),
                                fitted=a, frequency_shift=b-a, conditional_shift=c-b, August=c))
    summary = []
    for name in data:
        rows = [r for r in details if r['metric']==name]
        summary.append(dict(metric=name,**{key:sum(r[key] for r in rows) for key in
            ('fitted','frequency_shift','conditional_shift','August')}))
    with (OUT/'frontier_transport.csv').open() as existing:
        ref = {(r['target'],r['kind']):r for r in csv.DictReader(existing) if float(r['tau'])==.03}
    for r in summary:
        for target, key in [('plan','fitted'), ('August','August')]:
            met = r['metric']
            col = 'spend' if met=='priced_spend' else met
            gap = float(ref[target,'pure'][col])-float(ref[target,'mixed'][col])
            assert abs(r[key]-gap*(PRICE if met=='priced_spend' else 1)) < TOL
    write_csv('delta03', summary)
    write_csv('delta03_by_tuple', details)


def settings():
    yield 'known', ('known', 0., 0.)
    for radius in (.01, .02, .05, .10):
        yield 'joint_tv_%02d'%round(100*radius), ('joint', 0., radius)
    for kind in ('single', 'pair'):
        for width in (0., .01, .02, .05):
            for prior_radius in (0., .05):
                yield ('%s_%02d_p%02d'%(kind, round(100*width), round(100*prior_radius)),
                       (kind, width, prior_radius))


def tie_ranges(problem, fitted_J, law, masks):
    """Diagnostic ranges across near-tied training solutions, using evaluation labels.

    Retain the same 1e-10 numerical tolerance on worst training harm and
    allow at most 1e-8 excess in fitted J relative to the stored rule.
    This diagnostic does not change any policy selected for replay.
    """
    flow = problem.flow
    size = len(problem.J)
    bounds = problem.bounds[:-1]+[(0.,problem.floor+SLACK)]
    A = vstack([problem.A, sparse(1000*problem.J)])
    b = np.r_[problem.b, 1000*(fitted_J-1+1.e-8)]
    def pad(row):
        return np.pad(row,(0,size-len(row)))
    def extreme(cost):
        z = solve(cost*1000,A,b,problem.E,flow.f,bounds)
        return z.fun/1000
    j = pad(-law.ravel()@flow.T + PRICE*law.sum(1)@flow.C)
    # H_j = offset_j + coeff_j @ variables.
    H = [(weights.sum(),pad(-weights.ravel()@flow.T)) for weights in masks*law]
    largest = max(offset-extreme(-coeff) for offset,coeff in H)
    mat = vstack([hstack([A,sparse((len(b),1))]),
                  sparse(np.array([np.r_[c,-1.] for _,c in H]))])
    rhs = np.r_[b,[-off for off,_ in H]]
    eq = hstack([problem.E,sparse((len(flow.f),1))])
    smallest = solve(np.r_[np.zeros(size),1.],mat,rhs,eq,flow.f,bounds+[(0.,1.)]).fun
    return dict(min_H=smallest,max_H=largest,min_J=1+extreme(j),max_J=1-extreme(-j))


def main():
    raw = json.loads((OUT/'frontier_inputs.json').read_text())
    assert raw['order'] == ['G1','L0','P0']
    masks = np.eye(K)[np.asarray(raw['labels'])]
    fees = np.asarray(raw['spend'])
    july = np.asarray(raw['counts']['July'], dtype=float)
    assert july.sum()==3868
    fit = .99 * july / july.sum() + .01/N
    flow = Flow(fit)
    rules = {}
    training, front, union = [], [], []
    tests, faces = [], {}
    # Fixed retrospective sensitivity design. No target label enters the solver during fitting.
    for gamma in (0., .1, 1., 10.):
        rules[f'penalty_{gamma:g}'] = flow.penalised(fit,masks,gamma)
    base = replay(rules['penalty_0'])
    for name, args in settings():
        ambiguity = Ambiguity(fit, *args)
        tests.append((name, ambiguity))
        problem = Robust(flow, masks, ambiguity)
        floor = problem.floor
        top = adverse(ambiguity, base, masks)
        assert floor <= top+TOL
        for frac in (0., .25, .50, .75, 1.):
            threshold = floor + frac*(top-floor)
            key = name + '_f%03d'%round(100*frac)
            rules[key] = problem.target(threshold) if frac < 1 else rules['penalty_0']
            decision = replay(rules[key])
            worst = adverse(ambiguity, decision, masks)
            assert floor-TOL <= worst <= threshold+TOL
            row = dict(name=name, rule=key, width=args[1], radius=args[2],
                       floor=floor, fraction=frac, limit=threshold, verified=worst,
                       **metrics(fit, decision, masks, fees))
            front.append(row)
            if frac == 0:
                training.append(row)
        if name in ('known','single_00_p00','pair_00_p00','pair_00_p05','joint_tv_05'):
            faces[name] = problem, training[-1]['J']
        # Compare with protecting the union of correct incumbents.
        merged = masks.max(0, keepdims=True)
        other = Robust(flow, merged, ambiguity)
        ukey = name+'_union'
        rules[ukey] = other.target(other.floor)
        validation = adverse(ambiguity, replay(rules[ukey]), merged)
        assert abs(validation-other.floor) < TOL
        assert floor-TOL <= other.floor <= len(masks)*floor+TOL
        union.append(dict(name=name, rule=ukey, separate=floor, family=other.floor,
                          verified=validation))
        print(name, 'separate %.8f union %.8f'%(floor, other.floor), flush=True)
    opt = {r['name']:r['floor'] for r in training}
    assert abs(opt['known'] - .023864849196086863) < TOL
    for i in (0, 1, 2, 5):
        for prior_radius in (0, 5):
            suffix = '_%02d_p%02d'%(i, prior_radius)
            assert opt['known'] <= opt['pair'+suffix]+TOL <= opt['single'+suffix]+2*TOL
    # Holdout labels enter after the final policy has been frozen.
    laws = {'plan':fit, **{n:np.asarray(t,dtype=float)/np.sum(t)
                           for n,t in raw['counts'].items()}}
    scores, coverage = [], []
    for key, rule in rules.items():
        pred = replay(rule)
        for target, law in laws.items():
            scores.append(dict(rule=key, target=target, **metrics(law,pred,masks,fees)))
    for target, law in laws.items():
        gaps = shifts(fit,law)
        for name, amb in tests:
            coverage.append(dict(target=target, name=name, inside=amb.contains(law), **gaps))
    ties = []
    for name, (problem, trainJ) in faces.items():
        for target in ('August','new_lots'):
            ranges = tie_ranges(problem,trainJ,laws[target],masks)
            stored = next(s for s in scores if s['rule']==name+'_f000' and s['target']==target)
            for key,metric in [('J','J'), ('H','worst')]:
                assert ranges['min_'+key]-TOL <= stored[metric] <= ranges['max_'+key]+TOL
            ties.append(dict(name=name,target=target,**ranges))
    write_csv('ties', ties)
    decomposition(fit, laws['August'], masks)
    for name, rows in [('training', training), ('frontier', front), ('union', union),
                       ('replay', scores), ('coverage', coverage)]:
        write_csv(name, rows)
    (OUT/'dro_rules.json').write_text(json.dumps(rules, separators=(',',':'), allow_nan=False)+'\n')
    print('Verified', len(rules), 'policies on all 81 tuples across', len(laws), 'laws.')


if __name__ == '__main__':
    main()
