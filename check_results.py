"""Numerical cross-check of the key claims from the supplied result tables. No downloads."""
from pathlib import Path
from fractions import Fraction as F
import pandas as pd
import numpy as np
import sys
results=Path(__file__).resolve().parent/'study'/'results'
def tab(name):return pd.read_csv(results/(name+'.csv'))
def near(a,b,tol=5.1e-6):np.testing.assert_allclose(a,b,rtol=0,atol=tol)
assert __debug__, 'Run without optimisation'
r=tab('rational_witness')
deltas=[F(a) for a in r.delta]
assert deltas==[F(0),F(8141,47100),F(129,500)]
for d,row in zip(deltas,r.itertuples()):
    assert min(map(F,[row.stop,row.Y,row.W,row.C,row.D]))==F(row.value)==min(
        F('0.19368')+F('1.692')*d,F('0.35650')+F('0.75')*d,F('.55'))
a=tab('minimax_bands')
near(a.minimax,np.minimum(.55,np.minimum(.19368+1.692*a.delta,.3565+.75*a.delta)),1e-8)
s=tab('dirichlet')
near(s.gt10.to_numpy()[[0,2,3]],np.array([.010355,.080490,.230453]),.00000051)
assert len(s)==6 and tab('dirichlet_checks').max_order_difference.max()<1e-35
x=tab('separation')
assert x[x.stratum=='all'].n.sum()==600000
assert x.loc[x.stratum=='margin_ge_020','gt_05'].tolist()==[1347,5240,18709]
v=tab('leaf_validation')
assert len(v)==48 and v.max_conditional_gap.max()<5e-15
assert tab('leaf_scaling').cells.to_list()==[87,390,1628,7363]
y=tab('leaf_textile')
near(y[y.width==.1].upper_T_minus_R,[.05888,-.00492])
t=tab('rollout')
assert len(t)==80 and (t.greedy_objective>t.sweep_objective+1e-10).sum()==68
assert (t.sweep_objective<=t.greedy_objective+1e-10).all()
assert t.loc[t.n>32,'dp_objective'].isna().all()
print('Passed: rational endpoints, LP, integration, random menus, paired bounds, rollout')
offline='--offline' in sys.argv
p=tab('knit_replay' if offline else 'policy_replay')
assert (p.max_path<=p.cap+1e-10).all()
assert p.nominal_minus_dp.min()>=-1e-10
f=p[(p.cap==1)&(p.price==.1)]
w=f[f.environment=='August'].set_index('method')
assert w.loc[['greedy','dp'],'errors'].tolist()==[532,403]
near(w.loc[['greedy','fixed','dp'],'J'],[.15818,.18512,.13868])
g=tab('knit_gates').query("cap==1 & price==.1 & environment=='August' & method=='fixed'")
near(g.J.iloc[0],.13744)
m=tab('missing').query("weight==20 & price==.1 & environment=='August'").set_index('select')
assert m.loc[['observed','upper'],'changed_unknown'].to_list()==[102,1]
near([m.loc['upper','lower'],m.loc['upper','upper']],[-.01921,-.01433])
assert tab('textile_counts').iloc[0].unknown==4449
b=tab('finite_batch').query("dataset=='knit' & method=='empirical' & m==298")
near(b.pass_probability.iloc[0],.94208)
near(b.expected_relative_saving.iloc[0],.13025)
print('Passed: panel limits, textile results, missing labels, finite batch')
if not offline:
    for m,expected in [('greedy',[18,45,7]),('fixed',[18,29,23])]:
        z=p[(p.method==m)&(p.environment!='August_new')].test_minus_dp
        assert [(z>1e-10).sum(),(z.abs()<=1e-10).sum(),(z< -1e-10).sum()]==expected
    q=f[f.method=='fixed']
    assert (q[q.dataset=='gas'].test_minus_dp<0).sum()==3
    assert (q[q.dataset=='hyd'].test_minus_dp.abs()<1e-10).sum()==3
    print('Passed: 70 held-out settings and the hydraulic and gas comparisons')
