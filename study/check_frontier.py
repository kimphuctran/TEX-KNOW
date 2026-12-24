"""Independent exact certificate and forward replay checks on aggregates only.

No record-level data, optimiser or training library needed. Run with Python 3.10+.
"""
import csv
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from math import isclose

ROOT = Path(__file__).resolve().parent / 'results'


def read(name):
    return json.loads((ROOT / ('frontier_' + name + '.json')).read_text())


def rows(name):
    with (ROOT / (name + '.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def close(x, y):
    if not isclose(float(x), float(y), abs_tol=1e-9, rel_tol=0):
        raise AssertionError((x, y))


def replay(tree, x, state=(-1,)*4, p=1.):
    """Condition only on the current state, branching on actions explicitly."""
    choices = tree[state]
    close(sum(v for _, v in choices), 1)
    for act, prob in choices:
        assert 0 < prob <= 1
        if act < 0:
            assert -3 <= act <= -1
            yield -act-1, (4-state.count(-1))/4, p*prob
        else:
            assert 0 <= act < 4 and state[act] == -1
            assert act != 2 or state[1] >= 0  # construction before yarn
            child = state[:act] + (x[act],) + state[act+1:]
            yield from replay(tree, x, child, p*prob)


def main():
    if not __debug__:
        raise RuntimeError('Run without -O so assertion checks remain active')
    inp, cert, rules = (read(n) for n in ('inputs','certificates','rules'))
    names, refs, fees = inp['order'], inp['labels'], inp['spend']
    assert names == ['G1','L0','P0']
    tables = inp['counts']
    tables['plan'] = [[99*243*v + 3868 for v in row] for row in tables['July']]
    assert set(cert) == set(tables) == {'July','plan','August','new_lots'}
    floors = rows('frontier_floors')
    for tag, mass in tables.items():
        c = cert[tag]
        n = sum(map(sum, mass))
        assert n == c['denominator'] and len(mass) == 81
        w = list(map(F,c['weights']))
        q = [list(map(F,row)) for row in c['primal']]
        assert len(w) == 3 and len(q) == 81
        assert all(len(r) == 3 and min(r) >= 0 and sum(r) == 1 for r in [w]+q)
        assert sum(max(r) < 1 for r in q) == c['mixing_atoms'] <= 2
        loss = [sum(row[r[i]]*(1-q[i][r[i]]) for i,row in enumerate(mass))/n
                for r in refs]
        # Independent dual in terms of maximal saved correct mass by label.
        lb = F(0)
        for i,row in enumerate(mass):
            gain = [sum(w[j]*row[a] for j,r in enumerate(refs) if r[i] == a)
                    for a in range(3)]
            lb += sum(gain)-max(gain)
        assert loss == list(map(F,c['harm'])) and max(loss) == F(c['rate']) == lb/n
        curve = [r for r in floors if r['law'] == tag]
        h = [float(r['minimum_worst_harm']) for r in curve]
        assert [float(r['cap']) for r in curve] == [.25,.5,.75,1.] and h == sorted(h,reverse=True)
        close(h[-1],lb/n)
        close(curve[-1]['full_pure_floor'],c['pure_numerator']/n)
    transfers = rows('frontier_transport')
    assert len(transfers) == len(tables)*len(rules) == 20
    for row in transfers:
        tree = {tuple(s):acts for s,acts in rules[row['kind']+'_'+row['tau']]}
        mass = tables[row['target']]
        n = sum(map(sum,mass))
        harms, costs = [0.]*3, [0.]*3
        error = spend = 0.
        for i,x in enumerate(product(range(3),repeat=4)):
            f = mass[i]
            m = sum(f)
            choices = list(replay(tree,x))
            close(sum(t[2] for t in choices),1)
            if row['kind'] == 'pure':
                assert len(choices) == 1
            for j,r in enumerate(refs):
                costs[j] += (m-f[r[i]]+.1*m*fees[j][i])/n
            for a,c,p in choices:
                error += (m-f[a])*p/n
                spend += m*c*p/n
                for j,r in enumerate(refs):
                    harms[j] += f[r[i]]*p*(a != r[i])/n
        J = error+.1*spend
        values = dict(error=error,spend=spend,J=J,best_reference_J=min(costs),
                      worst_harm=max(harms),max_gap=J-min(costs),**dict(zip(names,harms)))
        for key,v in values.items():
            close(v,row[key])
        if row['target'] == 'plan':
            assert max(harms) <= float(row['tau'])+1e-9
    tests = rows('robust_family_checks')
    assert len(tests) == 48
    for r in tests:
        close(r['lp'], r['direct'])
    for example in ('modular','ratio'):
        for r in rows('robust_family_'+example):
            close(r['robust_lp'],r['robust_formula'])
            close(r['known_law_witness_lp'],r['known_law_formula'])
    bands = rows('robust_family_knit')
    assert len(bands) == 8 and max(float(r['residual']) for r in bands)<1e-10
    for r in bands:
        if r['mode']=='harm':
            close(r['harm_floor'], float(r['violation'])+float(r['tau']))
    print('Passed 4 exact full-cap certificates, 20 forward replays and robust game checks.')


if __name__ == '__main__':
    main()
