"""Role switches and a matched construction/yarn control for the knitting study.

Run python access_cost.py from study/. Uses the preprocessed extract. All choices
are fixed for this retrospective replay of previously inspected outcomes. A change of panel owner between adjacent physical
requests counts once. No time, actual communication or measured labour costs
are inferred. Any switch surcharge is in loss units outside the credit cap.
"""
from functools import lru_cache
from fractions import Fraction
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier

import experiment as exp
from counterfactual import lift
from ontology import catalog
from policy_replay import singleton_outputs
from release_audit import audit
from team import Team, SEED
from threadpoolctl import threadpool_limits
from controls import adaptive_control, channels
from controls.summary import summary

OUT = Path('results')


def exact_actions(d, g, greedy=False):
    """Recover paths, not just masks, from integer Bellman or greedy scores."""
    mult = round(1000 * g.price)
    assert mult == 1000 * g.price and g.cap == 1

    @lru_cache(None)
    def score(s):
        mask = sum(1 << i for i, x in enumerate(s) if x != d.k)
        assert g.closed(mask)
        best = d.stop[s], -1
        for i, children in d.next[s].items():
            if not g.ready(mask, i):
                continue
            cost = mult * d.c[i] * d.mass[s]
            if greedy:
                cost += sum(d.stop[z] for z in children)
                if (d.stop[s] - cost) * 10**10 <= d.mass[s] * d.total * 1000:
                    continue
            else:
                cost += sum(score(z)[0] for z in children)
            best = min(best, (cost, i))
        return best
    return score


def exact_path(d, action, row):
    s, path = d.root, []
    while True:
        j = action(s)[1]
        if j < 0:
            return tuple(path), d.label[s]
        path.append(j)
        s = d.next[s][j][row[j]]


def compiled_path(nodes, row):
    pos, path = 0, []
    while True:
        node = nodes[pos]
        j = node['action']
        if j < 0:
            return tuple(path), node['label']
        path.append(j)
        pos = node['children'][row[j]]


def profile(g, path):
    mask = 0
    for j in path:
        assert g.ready(mask, j)
        mask |= 1 << j
    owners = [g.owners[j] for j in path]
    assert sum(g.panels[j]['cost'] for j in path) <= g.cap
    return (len(path), owners.count('A'), owners.count('B'),
            sum(a != b for a, b in zip(owners, owners[1:])), mask)


def run():
    # Keep textile_counts.csv and other saved results untouched.
    old = exp.OUT
    try:
        with TemporaryDirectory() as tmp:
            exp.OUT = Path(tmp)
            data = exp.textile(None)
    finally:
        exp.OUT = old
    train, plan, hold = next(exp.splits('knit', data))
    x, k = singleton_outputs(data, train)
    assert not (train & plan | train & hold['August'] | plan & hold['August']).any()
    assert k == 3 and np.all(~hold['August_new'] | hold['August'])
    tuples = list(product(range(k), repeat=4))
    policies = {}

    for mode in ('base', 'ordered'):
        g = catalog(mode)
        assert g.owners == ['A', 'A', 'B', 'B'] and g.cost == [1, 1, 1, 1]
        assert [p['id'] for p in g.panels] == ['Machine', 'Construction', 'Yarn', 'Stitch']
        assert g.price == .1 and g.cap == 1
        e = Team(x[plan], data['y'][plan], k, data['cost'], g.cap, g.price, g)
        d = e.d
        plans = d.plan(g.cap, g.price, g)
        if mode == 'base':
            base_greedy = plans['greedy']
            old_action = exact_actions(d, g, greedy=True)
        for method in ('dp', 'greedy'):
            policy = plans[method]
            actions = exact_actions(d, g, greedy=(method == 'greedy'))
            paths = {}
            for row in tuples:
                path, label = exact_path(d, actions, row)
                assert label == policy['pred'][row]
                assert profile(g, path)[-1] == policy['masks'][row]
                paths[row] = path
            policies[mode, method] = policy['pred'], paths
        learned = e.train()
        for name, fit in [('team', learned), ('coordinated', e.repair(learned)),
                          ('single', e.train(solo=True))]:
            pred, cost, nodes = e.compile(fit)
            paths = {}
            for row in tuples:
                path, label = compiled_path(nodes, row)
                assert label == pred[row] and profile(g, path)[0] / 4 == cost[row]
                paths[row] = path
            policies[mode, name] = pred, paths
            if name != 'team':
                assert np.array_equal(pred, plans['dp']['pred'])
                assert paths == policies[mode, 'dp'][1]
        print(mode, 'coordinated, single and DP traces match on', len(tuples), 'tuples')

    # Physical replay. Construction is inserted before yarn and retained.
    assert g.bits == (0, 0, 2, 0)
    pred, _, masks = lift(d, base_greedy, g, g.price)
    paths, full = {}, np.empty_like(pred)
    for row in tuples:
        oldpath, label = exact_path(d, old_action, row)
        assert oldpath[0] == 2 and pred[row] == label
        path = (1,) + tuple(j for j in oldpath if j != 1)
        assert profile(g, path)[-1] == masks[row]
        paths[row] = path
        full[row] = d.label[tuple(row[j] if j in path else k for j in range(4))]
    policies['ordered', 'L0'] = pred, paths
    policies['ordered', 'P0'] = full, paths

    # Fixed pair. Use the same smoothed posterior and tie rule as the policy.
    pairs = {row: (1, 2) for row in tuples}
    fixed = np.empty_like(pred)
    for row in tuples:
        fixed[row] = d.label[k, row[1], row[2], k]
    policies['ordered', 'message_pair'] = fixed, pairs
    # Raw pair matches experiment.panels() for mask 6, without fitting other masks.
    cols = np.isin(data['group'], [1, 2])
    model = ExtraTreesClassifier(n_estimators=96, min_samples_leaf=2, max_features='sqrt',
                                 random_state=exp.SEED + 6, n_jobs=1)
    model.fit(data['x'][train][:, cols], data['y'][train])
    raw = model.predict(data['x'][:, cols])

    totals, contrasts, limits = [], [], []
    for cohort, subset in hold.items():
        obs = x[subset]
        y = data['y'][subset]
        n = len(y)
        results = {}

        def add(mode, method, labels, paths):
            graph = catalog(mode)
            profiles = {row: profile(graph, path) for row, path in paths.items()}
            a = np.array([profiles[tuple(row)] for row in obs])
            purchases, own_a, own_b, switches, _ = a.T
            assert np.array_equal(own_a + own_b, purchases)
            cost = purchases / 4
            results[mode, method] = labels, cost, switches
            totals.append(dict(cohort=cohort, access=mode, method=method, n=n,
                               errors=int((labels != y).sum()), spend=cost.mean(),
                               loss=(labels != y).mean() + graph.price * cost.mean(),
                               requests=purchases.sum(), requests_A=own_a.sum(),
                               requests_B=own_b.sum(), switches=switches.sum(),
                               both_owners=int((switches > 0).sum())))
        for (mode, method), (pred, paths) in policies.items():
            add(mode, method, pred[tuple(obs.T)], paths)
        add('ordered', 'raw_pair', raw[subset], pairs)
        for candidate, reference in [('message_pair', 'raw_pair'), ('coordinated', 'message_pair'),
                                     ('coordinated', 'raw_pair')]:
            a, ca, sa = results['ordered', candidate]
            r, cr, sr = results['ordered', reference]
            harm = int(((a != y) & (r == y)).sum())
            benefit = int(((a == y) & (r != y)).sum())
            assert harm - benefit == (a != y).sum() - (r != y).sum()
            contrasts.append(dict(cohort=cohort, candidate=candidate, reference=reference,
                                  n=n, disagreements=int((a != r).sum()), harm=harm,
                                  benefit=benefit, extra_requests=int(4 * (ca - cr).sum()),
                                  extra_switches=int((sa - sr).sum())))
        if cohort != 'August':
            continue
        a, ca, sa = results['ordered', 'coordinated']
        for ref in ('greedy', 'L0', 'P0'):
            r, cr, sr = results['ordered', ref]
            v = audit(y, a, r, ca, cr, price=g.price, frac=.25, alpha=g.alpha,
                      tau=g.tau, seed=SEED)
            # N times upper gap, in exact units. Separate from the direct joint test.
            delta = int((sa - sr).sum())
            costs = Fraction(int(4 * (ca - cr).sum()), 40)
            base = v['upper_harm'] - v['lower_benefit'] + costs
            true = v['harm'] - v['benefit'] + costs
            assert abs(float(base / n) - v['upper_gap']) < 1e-12
            assert delta > 0 and base < 0 and true < 0
            limits.append(dict(cohort=cohort, reference=ref, n=n, q=v['q'],
                               h_plus=v['upper_harm'], b_minus=v['lower_benefit'],
                               split_upper_times_n=float(base), census_gap_times_n=float(true),
                               extra_switches=delta, split_price_cutoff_exact=str(-base / delta),
                               split_price_cutoff=float(-base / delta),
                               census_price_cutoff=float(-true / delta)))
    # Keep the original three comparisons per cohort at the top. Each new
    # contrast comes from the same paired source as the detailed controls.
    study = Path(__file__).resolve().parent
    controls = study/'controls'/'results'
    with threadpool_limits(limits=1):
        channels.run(study,controls)
        adaptive_control.run(study,controls)
    costs,pairs=summary(controls)
    totals.extend(costs)
    contrasts.extend(pairs)
    for name, rows in [('access_cost', totals), ('access_pair', contrasts),
                       ('access_switch', limits)]:
        df = pd.DataFrame(rows)
        print(df.to_string(index=False))
        df.to_csv(OUT / (name + '.csv'), index=False)


if __name__ == '__main__':
    run()
