"""Knitting sensitivity to alternating ownership priority and critic update order.

Run from study/ with python sensitivity.py to refit from data/knit.csv.gz.
Use python sensitivity.py --verify for checks on the aggregate tables alone.
The changed priority applies throughout training and replay. No held-out
observations are used for tuning. The new-lot group is nested within August.
"""
import argparse
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from scipy.special import softmax

import experiment as exp
from ontology import catalog
from policy_replay import singleton_outputs
from team import Team, ETA, STEPS, SEED

OUT = Path(__file__).resolve().parent / 'results'
SEEDS = (None, *range(SEED, SEED + 10))
WORKFLOWS = ('base', 'ordered')
CAPS = (.5, 1.)
PRICE = .1


def fit_b_then_a(env, seed, reverse):
    """Same initial logits for each owner as Team.train; only swap update order."""
    env.first = (env.depth + int(reverse)) % 2
    rng = np.random.default_rng(seed)
    logits = [np.where(mask, 0. if seed is None else rng.normal(0, .1, mask.shape), -np.inf)
              for mask in env.mask]
    pi = [softmax(z, axis=1) for z in logits]
    previous = None
    for step in range(STEPS + 1):
        q, value = env.evaluate(env.combine(pi))
        if previous is None:
            initial = value[0]
        else:
            assert np.max((value - previous)[env.active]) < 1e-10
        if step == STEPS:
            break
        previous = value
        for g in (1, 0):
            logits[g] -= ETA * env.conditional(g, q, pi[1 - g])
            pi[g] = softmax(logits[g], axis=1)
    bids = np.column_stack([p.argmax(1) for p in pi])
    pure = env.combine([np.eye(env.n + 1)[b] for b in bids.T])
    q, v = env.evaluate(pure)
    return dict(actions=pure.argmax(1), bids=bids, q=q, v=v, initial=initial,
                soft_J=value[0], nominal_J=v[0], priority=env.first.copy())


def fit():
    # Keep the loader's auxiliary split-count file separate from the release.
    previous = exp.OUT
    try:
        with TemporaryDirectory() as td:
            exp.OUT = Path(td)
            data = exp.textile(None)
    finally:
        exp.OUT = previous
    train, plan, test = next(exp.splits('knit', data))
    assert not (train & plan).any()
    assert not ((train | plan) & test['August']).any()
    assert not (test['August_new'] & ~test['August']).any()
    x, k = singleton_outputs(data, train)
    y = data['y']
    rows = []
    for mode, cap in product(WORKFLOWS, CAPS):
        graph = catalog(mode)
        env = Team(x[plan], y[plan], k, data['cost'], cap, PRICE, graph)
        dp = env.d.plan(cap, PRICE, graph)['dp']
        greedy = env.d.plan(cap, PRICE, graph)['greedy']
        for seed in SEEDS:
            for priority, order in [('solo', 'solo'), *product('AB', ['AB', 'BA'])]:
                if order == 'BA':
                    raw = fit_b_then_a(env, seed, priority == 'B')
                else:
                    raw = env.train(seed=seed, reverse=priority == 'B', solo=priority == 'solo')
                for stage, rule in [('learned', raw), ('updated', env.repair(raw))]:
                    pred, cost, nodes = env.compile(rule)
                    assert rule['nominal_J'] >= dp['nominal_J'] - 1e-10
                    first = nodes[0]['action']
                    base = dict(workflow=mode, cap=cap, price=PRICE,
                                seed='uniform' if seed is None else str(seed),
                                priority=priority, update_order=order, stage=stage,
                                first=graph.panels[first]['id'] if first >= 0 else 'stop',
                                fitted_J=rule['nominal_J'], dp_fitted_J=dp['nominal_J'],
                                max_spend=cost.max(),
                                dp_label_mismatches=int((pred != dp['pred']).sum()),
                                dp_cost_mismatches=int((cost != dp['cost']).sum()))
                    for name, mask in test.items():
                        ix = tuple(x[mask].T)
                        miss = pred[ix] != y[mask]
                        bill = cost[ix]
                        lost = miss & (greedy['pred'][ix] == y[mask])
                        rows.append(dict(**base, environment=name, n=int(mask.sum()),
                                         errors=int(miss.sum()), spend=bill.mean(),
                                         J=miss.mean() + PRICE * bill.mean(),
                                         harm_count=int(lost.sum())))
    return pd.DataFrame(rows)


def verify(d):
    assert set(d.seed) == {'uniform', *map(str, SEEDS[1:])}
    assert set(d.workflow) == set(WORKFLOWS) and set(d.cap) == set(CAPS)
    assert set(d.stage) == {'learned', 'updated'}
    assert set(zip(d.environment, d.n)) == {('August', 4300), ('August_new', 1168)}
    assert set(zip(d.priority, d.update_order)) == {('solo', 'solo'), *product('AB', ['AB', 'BA'])}
    keys = ['workflow', 'cap', 'seed', 'priority', 'update_order', 'environment']
    assert len(d) == 2 * 2 * len(SEEDS) * 5 * 2 * 2
    fitted = d.pivot(index=keys, columns='stage', values='fitted_J')
    assert (fitted.updated <= fitted.learned + 1e-10).all()
    assert (d.max_spend <= d.cap).all() and (d.price == PRICE).all()
    assert (d.fitted_J >= d.dp_fitted_J - 1e-10).all()
    assert np.allclose(d.J, d.errors / d.n + d.price * d.spend, rtol=0, atol=1e-12)
    assert d.harm_count.between(0, d.errors).all()
    anchor = pd.read_csv(OUT / 'ontology_comparison.csv')
    for row in anchor.itertuples():
        if row.policy not in ('team', 'repair', 'solo'):
            continue
        take = d[(d.environment == 'August') & (d.seed == 'uniform') & (d.cap == 1) &
                 (d.workflow == row.workflow) &
                 (d.priority == ('solo' if row.policy == 'solo' else 'A')) &
                 (d.update_order == ('solo' if row.policy == 'solo' else 'AB')) &
                 (d.stage == ('updated' if row.policy == 'repair' else 'learned'))]
        assert len(take) == 1
        a = take.iloc[0]
        assert a.errors == row.errors and a.harm_count == row.harm and a['first'] == row.first
        assert abs(a.J - row.loss) < 1e-12
    seeds = pd.read_csv(OUT / 'initialisations_knit.csv', dtype={'seed': str})
    for row in seeds.itertuples():
        take = d[(d.workflow == 'base') & (d.cap == 1) & (d.seed == row.seed) &
                 (d.environment == row.environment) & (d.stage == 'learned') &
                 (d.priority == ('solo' if row.actor == 'solo' else 'A')) &
                 (d.update_order == ('solo' if row.actor == 'solo' else 'AB'))]
        assert len(take) == 1 and abs(take.iloc[0].J - row.J) < 1e-12
    team = d[d.priority != 'solo']
    print('Checked', len(d), 'aggregate rows, including', len(team) // 4, 'team fits.')
    print(team.groupby(['cap', 'environment', 'workflow', 'stage']).J.agg(['min', 'max']).round(6))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--verify', action='store_true', help='Check the released aggregate file only')
    path = OUT / 'sensitivity.csv'
    if cli.parse_args().verify:
        verify(pd.read_csv(path, dtype={'seed': str}))
    else:
        results = fit()
        verify(results)
        results.to_csv(path, index=False)
