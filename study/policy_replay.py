"""Empirical Bellman design on frozen categorical panel outputs.

Run from study with: python policy_replay.py ../input
Only singleton panel predictions are observed. This is a separate policy
family from experiment.py, where a model can use raw columns of multiple
panels jointly. Held-out labels are used only to score frozen policies.
"""
from pathlib import Path
from itertools import product
from tempfile import TemporaryDirectory
import sys

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
import experiment as exp


def singleton_outputs(D, train):
    """Match the exact singletons, seeds and tie behaviour of exp.panels()."""
    X, y = D['x'], D['y']
    k = len(np.unique(y[train]))
    assert np.array_equal(np.unique(y[train]), np.arange(k))
    outputs = []
    for j in range(len(D['cost'])):
        cols = D['group'] == j
        model = ExtraTreesClassifier(n_estimators=96, min_samples_leaf=2,
                  max_features='sqrt', random_state=exp.SEED+(1 << j), n_jobs=1)
        model.fit(X[train][:, cols], y[train])
        outputs.append(model.predict(X[:, cols]))
    return np.column_stack(outputs).astype(int), k


class Design:
    """Exact arithmetic for the 99:1 validation / uniform joint mixture."""
    def __init__(self, x, y, k, costs):
        self.k, self.n = k, len(costs)
        self.c = [int(a) for a in costs]
        assert all(v > 0 and v == a for v, a in zip(self.c, costs))
        self.total = sum(self.c)
        self.spend = [sum(v for j, v in enumerate(self.c) if m & (1 << j))
                      for m in range(1 << self.n)]
        self.root = (k,) * self.n  # k denotes an unobserved categorical output
        # Each complete (outcomes, class) atom has probability
        # (99 * k**(n+1) * count + N) / (100 * N * k**(n+1)).
        atoms = k ** (self.n+1)
        self.den = 100 * len(y) * atoms
        assert self.den < np.iinfo(np.int64).max
        joint = np.zeros((k,) * (self.n+1), dtype=np.int64)
        np.add.at(joint, tuple(x.T) + (y,), 1)
        self.observed = joint.sum(-1) > 0
        joint = joint * (99 * atoms) + len(y)
        for i in range(self.n):
            joint = np.concatenate((joint, joint.sum(axis=i, keepdims=True)), axis=i)

        # A stop has units of mass * total panel cost * 1000. All products
        # below use Python integers to avoid rounding in policy comparisons.
        self.scale = self.den * self.total * 1000
        self.mass, self.stop, self.label, self.next = {}, {}, {}, {}
        self.states = [[] for _ in self.spend]
        for s in product(range(k+1), repeat=self.n):
            w = joint[s]
            self.mass[s] = int(w.sum())
            self.stop[s] = (self.mass[s] - int(w.max())) * self.total * 1000
            self.label[s] = int(w.argmax())
            mask = sum(1 << i for i, z in enumerate(s) if z != k)
            self.states[mask].append(s)
            self.next[s] = {i: [s[:i]+(v,)+s[i+1:] for v in range(k)]
                            for i, z in enumerate(s) if z == k}
        assert self.mass[self.root] == self.den
        self.fixed_error = [sum(self.stop[s] for s in states) for states in self.states]

    def plan(self, cap, price, graph=None):
        """Solve all reachable partial states for a single price and hard cap."""
        mult = int(round(1000 * price))
        assert abs(mult / 1000 - price) < 1e-12
        limit = int(cap*self.total)
        if graph is not None and graph.cost != self.c:
            raise ValueError('Planning costs do not match the graph')
        feasible = [m for m, cost in enumerate(self.spend) if cost <= limit
                    and (graph is None or graph.closed(m))]
        fixed = min(feasible, key=lambda m: (self.fixed_error[m] +
                    mult * self.spend[m] * self.den, self.spend[m], m))
        policies = {name: {} for name in ['greedy', 'ratio', 'fixed', 'dp']}
        value = {}
        # Adding a test always increases its mask. At equal node objectives
        # DP stops first, then prefers the smallest panel index.
        for mask in reversed(feasible):
            for s in self.states[mask]:
                value[s] = self.stop[s]
                policies['dp'][s] = None
                policies['fixed'][s] = next((i for i in self.next[s]
                                              if fixed & (1 << i) and
                                              (graph is None or graph.ready(mask,i))), None)
                gi = ri = None
                best_g, best_r, divisor = 0, 0, 1
                for i, children in self.next[s].items():
                    if graph is not None and not graph.ready(mask,i):
                        continue
                    if self.spend[mask] + self.c[i] > limit:
                        continue
                    fee = self.mass[s] * mult * self.c[i]
                    continuation = fee + sum(value[t] for t in children)
                    if continuation < value[s]:
                        value[s] = continuation
                        policies['dp'][s] = i
                    benefit = self.stop[s] - fee - sum(self.stop[t] for t in children)
                    # Original net-gain cutoff 1e-10, in conditional units.
                    if benefit * 10**10 <= self.mass[s] * self.total * 1000:
                        continue
                    if benefit > best_g:
                        best_g, gi = benefit, i
                    if benefit * divisor > best_r * self.c[i]:
                        best_r, divisor, ri = benefit, self.c[i], i
                policies['greedy'][s] = gi
                policies['ratio'][s] = ri
        tables = {}
        for name, actions in policies.items():
            predictions = np.full((self.k,)*self.n, -1, dtype=int)
            purchases = np.full_like(predictions, -1)

            def visit(s, mask):
                i = actions[s]
                if i is None:
                    key = tuple(slice(None) if v == self.k else v for v in s)
                    predictions[key], purchases[key] = self.label[s], mask
                    return self.stop[s] + self.mass[s] * mult * self.spend[mask], 1
                assert graph is None or (graph.closed(mask) and graph.ready(mask,i))
                branches = [visit(t, mask | (1 << i)) for t in self.next[s][i]]
                return sum(a for a, _ in branches), sum(b for _, b in branches)

            J, leaves = visit(self.root, 0)
            assert (predictions >= 0).all() and (purchases >= 0).all()
            assert J >= value[self.root]
            if name == 'dp':
                assert J == value[self.root]
            if name == 'fixed':
                assert (purchases == fixed).all()
                assert J == self.fixed_error[fixed] + mult * self.spend[fixed] * self.den
            cost = np.asarray(self.spend)[purchases] / self.total
            assert cost.max() <= cap + 1e-12
            first = actions[self.root]
            tables[name] = dict(pred=predictions, cost=cost, masks=purchases,
                                nominal_J=J / self.scale, leaves=leaves,
                                first=-1 if first is None else first,
                                max_path=cost.max(), states=len(value),
                                fixed_mask=fixed if name=='fixed' else -1)
        return tables


def replay(tag, D):
    y = D['y']
    for train, val, holdouts in exp.splits(tag, D):
        assert not (train & val).any()
        x, k = singleton_outputs(D, train)
        from ontology import catalog
        graph = catalog() if tag=='knit' else None
        planner = Design(x[val], y[val], k, D['cost'])
        for cap, price in product(exp.CAPS, exp.PRICES):
            plans = planner.plan(cap, price, graph)
            for env, test in holdouts.items():
                assert not (test & (train | val)).any()
                idx = tuple(x[test].T)
                for name, info in plans.items():
                    err = info['pred'][idx] != y[test]
                    cost = info['cost'][idx]
                    vi = tuple(x[val].T)
                    vJ = (info['pred'][vi] != y[val]).mean() + price * info['cost'][vi].mean()
                    # Independent check: on the uniform joint component the
                    # expected error of any deterministic prediction is 1-1/k.
                    uniform = 1 - 1/k + price * info['cost'].mean()
                    assert abs(.99*vJ + .01*uniform - info['nominal_J']) < 1e-11
                    yield dict(dataset=tag, environment=env, train=train.sum(),
                               validation=val.sum(), n=test.sum(), cap=cap, price=price,
                               method=name, val_J=vJ, unseen_full_tuple=(~planner.observed[idx]).mean(),
                               errors=err.sum(), err=err.mean(), spend=cost.mean(),
                               max_spend=cost.max(), J=err.mean()+price*cost.mean(),
                               **{a: info[a] for a in ['first', 'fixed_mask', 'states',
                                                       'leaves', 'max_path', 'nominal_J']})


def main(root, knit_only=False):
    # Reuse the identical textile features without overwriting experiment tables.
    out = exp.OUT
    try:
        with TemporaryDirectory() as temp:
            exp.OUT = Path(temp)
            knit = exp.textile(root)
    finally:
        exp.OUT = out
    rows = list(replay('knit', knit))
    for tag in ([] if knit_only else ['hyd', 'gas']):
        with np.load(root / (tag+'.npz')) as archive:
            rows.extend(replay(tag, dict(archive)))
    frame = pd.DataFrame(rows)
    keys = ['dataset', 'environment', 'cap', 'price']
    dp = frame.loc[frame.method == 'dp', keys+['nominal_J', 'J']].rename(
        columns={'nominal_J': 'nominal_dp', 'J': 'test_dp'})
    frame = frame.merge(dp, on=keys, validate='many_to_one')
    frame['nominal_minus_dp'] = frame.nominal_J - frame.nominal_dp
    frame['test_minus_dp'] = frame.J - frame.test_dp
    frame.to_csv(out / ('knit_replay.csv' if knit_only else 'policy_replay.csv'), index=False)
    # August_new is a subset of August. Exclude it from aggregate counts.
    main = frame[frame.environment != 'August_new'].copy()
    main['dp_wins'] = main.test_minus_dp > 1e-10
    main['dp_loses'] = main.test_minus_dp < -1e-10
    main['ties'] = ~(main.dp_wins | main.dp_loses)
    summary = main.groupby(['dataset', 'method'], as_index=False).agg(
        settings=('J', 'size'), nominal_J=('nominal_J', 'mean'), test_J=('J', 'mean'),
        test_minus_dp=('test_minus_dp', 'mean'), dp_wins=('dp_wins', 'sum'),
        dp_loses=('dp_loses', 'sum'), ties=('ties', 'sum'))
    summary.to_csv(out / ('knit_summary.csv' if knit_only else 'policy_summary.csv'), index=False)
    print(summary.round(6).to_string(index=False))
    print(frame.query("cap==1 & price==.1")[['dataset','environment','method','first',
          'fixed_mask','nominal_J','err','spend','J','test_minus_dp']].round(6).to_string(index=False))


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'input'), '--knit-only' in sys.argv)
