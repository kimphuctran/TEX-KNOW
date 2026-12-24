"""Sharp comparisons of two deterministic test trees under marginal bands.

Python 3.10+ and NumPy/SciPy. Run 'python leaf_audit.py' to regenerate the
numerical checks in results/leaf_*.csv. All cases generated here are synthetic.
A terminal node is a zero-based integer action. Split(i, zero, one) takes the
zero branch on a negative test and the one branch on a positive test.
All tests are binary and have common, pre-existing outcomes for both trees.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix


@dataclass(frozen=True)
class Split:
    index: int
    zero: Split | int
    one: Split | int


def leaves(tree, costs, budget):
    """Return all disjoint cylinders, checking each path against its cap."""
    def walk(node, bits, spend):
        if isinstance(node, (int, np.integer)):
            yield bits, int(node), spend
            return
        i = node.index
        if not 0 <= i < len(costs) or i in bits:
            raise ValueError("Invalid or repeated test on path")
        spend += costs[i]
        if spend > budget + 1e-12:
            raise ValueError("Path exceeds the hard budget")
        for bit, child in enumerate((node.zero, node.one)):
            yield from walk(child, {**bits, i: bit}, spend)
    return list(walk(tree, {}, 0.0))


def audit(candidate, baseline, prior, lo, hi, costs, price, budget, loss=None):
    """Maximise candidate minus baseline loss over the SAME unknown law.

    lo, hi have shape (number of classes, number of tests), giving bounds on
    P(test positive | class). loss[action, class] defaults to zero-one loss.
    The LP is solved conditionally within each class, then averaged by prior.
    Returns the sharp upper bound U, per-class optima and LP diagnostics.
    """
    prior, lo, hi, costs = [np.asarray(a, float) for a in (prior, lo, hi, costs)]
    k, n = len(prior), len(costs)
    if (prior.ndim != 1 or costs.ndim != 1 or lo.shape != (k, n)
            or hi.shape != lo.shape or not np.isclose(prior.sum(), 1, atol=1e-12, rtol=0)
            or (prior < 0).any() or (costs <= 0).any()
            or price < 0 or budget < 0 or not np.all((0 <= lo) & (lo <= hi) & (hi <= 1))
            or not all(np.isfinite(a).all() for a in (costs, price, budget))):
        raise ValueError("Invalid prior, probability bands, cost, price or budget")
    loss = 1 - np.eye(k) if loss is None else np.asarray(loss, float)
    if loss.ndim != 2 or loss.shape[1] != k or not np.isfinite(loss).all():
        raise ValueError("Expected finite loss[action, class]")
    left, right = [leaves(t, costs, budget) for t in (candidate, baseline)]
    if not all(0 <= a < len(loss) for _, a, _ in left + right):
        raise ValueError("Undefined terminal action")

    # Each compatible pair gives one column. A fixed positive contributes to
    # row i, a fixed negative to row n+i, and unknown bits consume no slack.
    rows, cols, deltas = [], [], []
    for a, ia, ca in left:
        for b, ib, cb in right:
            if any(i in a and a[i] != value for i, value in b.items()):
                continue
            for i, value in (a | b).items():
                rows.append(i if value else n + i)
                cols.append(len(deltas))
            deltas.append(loss[ia] - loss[ib] + price * (ca - cb))
    m = len(deltas)
    A = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(2*n, m)).tocsr()
    equality = np.ones((1, m))
    bounds = np.hstack((hi, 1-lo))
    values, residuals, dual_gaps = [], [], []
    for d, rhs in zip(np.asarray(deltas).T, bounds):
        lp = linprog(-d, A_ub=A, b_ub=rhs, A_eq=equality, b_eq=[1.0], method="highs")
        if not lp.success:
            raise RuntimeError(lp.message)
        values.append(-lp.fun)
        # Signs follow the dual of the maximisation problem.
        dual = -lp.ineqlin.marginals
        beta = -lp.eqlin.marginals[0]
        dual_gaps.append(abs(beta + rhs @ dual + lp.fun))
        residuals.append(max(abs(lp.x.sum()-1), np.max(-lp.x),
                             np.max(A @ lp.x - rhs, initial=0),
                             np.max(d - (A.T @ dual + beta)), np.max(-dual, initial=0)))
    if max(residuals + dual_gaps) > 1e-7:
        raise ArithmeticError("LP primal/dual check failed")
    return dict(U=float(prior @ values), conditional=np.array(values),
                leaves_T=len(left), leaves_R=len(right), cells=m,
                nonzeros_per_class=A.nnz, max_residual=max(residuals),
                max_dual_gap=max(dual_gaps))


def full_check(candidate, baseline, prior, lo, hi, costs, price):
    """Independent enumeration oracle for tiny instances with 0–1 loss."""
    n = len(costs)
    if n > 12:
        raise ValueError("Full oracle reserved for small tests")
    X = (np.arange(2**n)[:, None] >> np.arange(n)) & 1

    def realised(tree):
        result = []
        for x in X:
            node, total = tree, 0.0
            while isinstance(node, Split):
                total += costs[node.index]
                node = node.one if x[node.index] else node.zero
            result.append((node, total))
        return np.array(result).T

    a, ca = realised(candidate)
    b, cb = realised(baseline)
    opt = []
    for h in range(len(prior)):
        d = (a != h).astype(float) - (b != h).astype(float) + price * (ca-cb)
        lp = linprog(-d, A_ub=np.vstack((X.T, -X.T)), b_ub=np.r_[hi[h], -lo[h]],
                     A_eq=np.ones((1, len(X))), b_eq=[1.0], method="highs")
        if not lp.success:
            raise RuntimeError(lp.message)
        opt.append(-lp.fun)
    return np.array(opt)


def textile():
    """Original synthetic example. Classes F, M, I and tests Y, W, C, D."""
    p = np.array([.25, .30, .45])
    q = np.array([[.93, .08, .08], [.08, .89, .12],
                  [.12, .18, .95], [.62, .58, .55]]).T
    c = np.array([2, 2, 3, 1])
    T = Split(1, Split(0, 2, 0), 1)
    G = Split(2, 1, 2)
    F = Split(1, Split(0, 2, 0), Split(0, 1, 1))
    for width in [0, .02, .05, .07, .071, .10, .15]:
        lo, hi = np.maximum(0, q-width), np.minimum(1, q+width)
        for label, R in [('greedy_C', G), ('fixed_WY', F)]:
            out = audit(T, R, p, lo, hi, c, .01, 4)
            ref = full_check(T, R, p, lo, hi, c, .01)
            np.testing.assert_allclose(out['conditional'], ref, atol=1e-9, rtol=0)
            if label == 'fixed_WY':
                np.testing.assert_allclose(out['U'], -.02 * (p @ lo[:, 1]), atol=1e-10)
            elif width == 0:
                np.testing.assert_allclose(out['U'], -.16282, atol=1e-10)
            yield dict(width=width, comparator=label, upper_T_minus_R=round(out['U'], 10),
                       full_upper=round(float(p @ ref), 10), cells=out['cells'],
                       guaranteed_margin=round(max(0, -out['U']), 10))


def validation(seed=8137, repetitions=48):
    """Random partially overlapping paths, allowing repeated bits across branches."""
    rng = np.random.default_rng(seed)
    for rep in range(repetitions):
        n = 4 + rep % 6
        k = int(rng.integers(2, 5))
        costs = rng.integers(1, 5, n)
        prior = rng.dirichlet(np.ones(k))
        price = rng.uniform(.002, .08)
        q = rng.uniform(.01, .99, (k, n))
        width = rng.uniform(0, .15, q.shape) if (rep // 6) % 2 else 0
        lo, hi = np.maximum(0, q-width), np.minimum(1, q+width)

        def grow(available, depth):
            if depth == 0 or rng.random() < .18:
                return int(rng.integers(k))
            i = int(rng.choice(available))
            rest = [j for j in available if j != i]
            return Split(i, grow(rest, depth-1), grow(rest, depth-1))

        def tree(root):
            rest = [j for j in range(n) if j != root]
            return Split(root, grow(rest, min(n-1, 4)), grow(rest, min(n-1, 4)))

        a, b = tree(0), tree(rep % 2)
        out = audit(a, b, prior, lo, hi, costs, price, sum(costs))
        ref = full_check(a, b, prior, lo, hi, costs, price)
        err = np.max(np.abs(out['conditional'] - ref))
        assert err < 1e-8
        yield dict(seed=seed, rep=rep, tests=n, classes=k, shared_root=int(rep%2==0),
                   bands='exact' if np.isscalar(width) else 'interval', cells=out['cells'],
                   U=out['U'], full_U=float(prior @ ref), max_conditional_gap=err,
                   max_residual=out['max_residual'], max_dual_gap=out['max_dual_gap'])


def scaling(seed=1184):
    """Balanced trees with n leaves each, one common root, union of n tests."""
    rng = np.random.default_rng(seed)
    for n in (16, 32, 64, 128):
        depth = n.bit_length()-1
        p = np.array([.25, .3, .45])
        q = rng.uniform(.05, .95, (len(p), n))

        def balanced(omitted):
            order = iter([0, *rng.permutation([j for j in range(1, n) if j != omitted])])
            def grow(h):
                if not h:
                    return int(rng.integers(len(p)))
                return Split(int(next(order)), grow(h-1), grow(h-1))
            return grow(depth)

        T, R = balanced(n-1), balanced(n-2)
        t0 = perf_counter()
        out = audit(T, R, p, q-.02, q+.02, np.ones(n), .01, depth)
        elapsed = perf_counter() - t0
        out.pop('conditional')
        yield dict(seed=seed, tests=n, classes=len(p), depth=depth,
                   full_vars_per_class=2**n, compressed_vars_per_class=out['cells'],
                   total_seconds=round(elapsed, 6), **out)


def main():
    directory = Path(__file__).resolve().parent / 'results'
    directory.mkdir(exist_ok=True)
    for name, run in [('textile', textile), ('validation', validation), ('scaling', scaling)]:
        rows = list(run())
        with (directory / f'leaf_{name}.csv').open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        print(name, len(rows), 'rows')


if __name__ == '__main__':
    main()
