from experiment import ROOT,csv,modes,F
from fractions import Fraction
import json
rows=list(csv.DictReader(open(ROOT/'results/policies.csv')))
assert len(rows)==1808
with open(ROOT/'results/summary.csv','w') as f:
 w=csv.writer(f)
 w.writerow('policy mean_error mean_cost mean_gap max_gap worse initial_stop pooled_brier'.split())
 for mode in modes:
    cases=[row for row in rows[:-8] if row['policy']==mode]
    dp=[row for row in rows[:-8] if row['policy']=='dp']
    gap=[F(x['exact'])-F(y['exact']) for x,y in zip(cases,dp)]
    assert min(gap)>=0
    n=sum(float(x['tests']) for x in cases)
    w.writerow([mode,*[sum(float(x[a]) for x in cases)/225 for a in ('error','cost')],float(sum(gap)/225),float(max(gap)),sum(x>F('1e-10') for x in gap),sum(int(x['defer_at_root']) for x in cases),sum(float(x['brier'] or 0)*float(x['tests']) for x in cases)/n if n else ''])
