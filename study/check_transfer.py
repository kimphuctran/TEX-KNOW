"""Standard-library audit of the aggregate knitting transfer results.

No optimisation package needed. Replays all stored policies; the robust
LPs themselves can be regenerated with transfer_dro.py.
"""
from pathlib import Path
from itertools import product
from math import isclose
import csv
import json

OUT = Path(__file__).resolve().parent / 'results'


def read(name):
    with (OUT / ('dro_' + name + '.csv')).open() as f:
        return list(csv.DictReader(f))


def check(x,y,tol=1.e-8):
    if not isclose(float(x),float(y),rel_tol=0,abs_tol=tol):
        raise ValueError(f'Inconsistent values {x}, {y}')


def walk(tree,x,state=(-1,)*4,mass=1.):
    choices = tree[state]
    check(sum(v for _,v in choices),1.)
    for code,p in choices:
        assert 0 < p <= 1
        if code < 0:
            assert -3 <= code <= -1
            yield -code-1,(4-state.count(-1))/4,mass*p
        else:
            assert 0 <= code < 4 and state[code]==-1
            assert code!=2 or state[1]>=0
            s = state[:code]+(x[code],)+state[code+1:]
            yield from walk(tree,x,s,mass*p)


def main():
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    data = json.loads((OUT/'frontier_inputs.json').read_text())
    rules = json.loads((OUT/'dro_rules.json').read_text())
    counts = data['counts']
    counts['plan'] = [[99*243*t+3868 for t in row] for row in counts['July']]
    scores = {(r['rule'],r['target']):r for r in read('replay')}
    assert len(scores)==len(rules)*len(counts)==520
    for name,r in rules.items():
        tree = {tuple(s):options for s,options in r}
        paths = [list(walk(tree,x)) for x in product(range(3),repeat=4)]
        for target,law in counts.items():
            n = sum(map(sum,law))
            row = scores[name,target]
            losses,harms = [0.]*3,[0.]*3
            error,spend,union = 0.,0.,0.
            for i,f in enumerate(law):
                refs = [labels[i] for labels in data['labels']]
                total = sum(f)
                check(sum(p for _,_,p in paths[i]),1.)
                for j,label in enumerate(refs):
                    losses[j] += (total-f[label]+.1*total*data['spend'][j][i])/n
                for a,c,p in paths[i]:
                    error += p*(total-f[a])/n
                    spend += p*c*total/n
                    union += p*sum(f[label] for label in set(refs) if label!=a)/n
                    for j,label in enumerate(refs):
                        harms[j] += p*f[label]*(a!=label)/n
            J = error+.1*spend
            for key, expected in dict(J=J,error=error,spend=spend,union=union,
                                      worst=max(harms),excess=J-min(losses),
                                      **dict(zip(data['order'],harms))).items():
                check(row[key],expected)
    floor = {r['name']:float(r['floor']) for r in read('training')}
    assert len(floor)==21
    check(floor['known'],.02386484919609)
    check(floor['single_00_p00'],.06062009016873)
    check(floor['pair_00_p00'],.03051231217478)
    check(floor['pair_00_p05'],.03299498223443)
    for r in read('frontier'):
        check(r['J'],scores[r['rule'],'plan']['J'])
        assert float(r['verified']) <= float(r['limit'])+1.e-7
        assert float(r['verified']) >= floor[r['name']]-1.e-7
    for r in read('union'):
        check(r['verified'],r['family'],1.e-7)
        assert floor[r['name']]-1.e-7 <= float(r['family']) <= 3*floor[r['name']]+1.e-7
    for r in read('ties'):
        row = scores[r['name']+'_f000',r['target']]
        for metric,field in [('H','worst'),('J','J')]:
            assert float(r['min_'+metric])-1.e-7 <= float(row[field]) <= float(r['max_'+metric])+1.e-7
    for r in read('delta03'):
        check(sum(float(r[k]) for k in ('fitted','frequency_shift','conditional_shift')),r['August'])
    print('Verified 130 rules, 520 replays, 21 training sets and 3% gap accounting.')


if __name__ == '__main__':
    main()
