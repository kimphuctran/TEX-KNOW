"""Check how GSM disagreements overlap the separate recorded rejection field.

Run after knit_source.py. No prediction of rejection or imputation of blank
fields. Output contains only aggregate counts for fixed August procedures.
"""
from pathlib import Path
import csv
import numpy as np
from counterfactual import inputs

def main():
    dataset, x, _, _, hold, agents, refs, _ = inputs()
    test = hold['August']
    z = tuple(x[test].T)
    y = dataset['y'][test]
    a = agents['A1'][0][z]
    rejected = dataset['reject'][test]
    assert set(np.unique(rejected)) == {-1, 0, 1}
    rows = []
    for key in ('G1', 'L0', 'P0', 'GSM_error'):
        flag = a != (y if key == 'GSM_error' else refs[key][0][z])
        assert flag.sum() == dict(G1=1074,L0=219,P0=90,GSM_error=403)[key]
        for on in (True,False):
            v = rejected[flag == on]
            pos, zero, unknown = (int(np.sum(v == t)) for t in (1,0,-1))
            rows.append(dict(contrast=key,flag=int(on),n=len(v),
                             positive=pos,zero=zero,unknown=unknown,
                             observed_rate=pos/(pos+zero),
                             lower=pos/len(v),upper=(pos+unknown)/len(v)))
        for k,total in [('n',4300),('positive',81),('zero',2422),('unknown',1797)]:
            assert sum(r[k] for r in rows[-2:]) == total
    file = Path(__file__).parent/'results'/'outcome_check.csv'
    with file.open('w',newline='') as f:
        writer=csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

if __name__ == '__main__':
    main()
