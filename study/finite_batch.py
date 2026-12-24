"""Finite-batch, label-free, random paired audits. Count audit costs in deploy-or-revert.
Each inspection plan has a separate, fixed m. Plans below are sensitivity scenarios.
No optional stopping. The full log supplies D for power, never for a live decision.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import hypergeom
from math import ceil
OUT=Path('results')
def limit(S,m,x,alpha=.05):
    if not (0<=x<=m<=S and 0<alpha<1): raise ValueError
    if not m: return S
    a=x; b=S-m+x
    while a<b:
        z=(a+b+1)//2
        if hypergeom.cdf(x,S,z,m)>alpha: a=z
        else: b=z-1
    return a
def plan(S,D,m,saving,alpha=.05):
    """Eligible only for nested panels with a constant saving in loss units per unaudited exit."""
    assert S>0 and 0<=m<=S and 0<=D<=S and saving>=0
    z=np.arange(max(0,m-S+D),min(m,D)+1)
    mass=hypergeom.pmf(z,S,D,m)
    assert abs(mass.sum()-1)<1e-8
    u=np.array([limit(S,m,int(x),alpha) for x in z])
    deploy=(u-z)<saving*(S-m)-1e-12
    miss=float(mass[u<D].sum())
    assert miss<=alpha+1e-9
    return dict(pass_probability=float(mass@deploy),coverage=float(1-miss),
                expected_units_saved=float(mass@deploy)*(S-m)*saving,
                upper_if_zero=limit(S,m,0,alpha))
def checks():
    # all feasible totals, sample sizes and observed counts at small S
    worst=0.; cases=0
    for S in range(1,21):
        for m in range(S+1):
            u=np.array([limit(S,m,x) for x in range(m+1)])
            for D in range(S+1):
                mis=hypergeom.pmf(np.arange(m+1),S,D,m)[u<D].sum()
                worst=max(worst,mis); cases+=1
                assert mis<=.05+1e-12
    print('Exact small finite populations:',cases,'maximum noncoverage',worst)
def main():
    checks()
    rows=[]
    for tag in ['knit','gas','hyd']:
        tr=pd.read_csv(OUT/(tag+'_traces.csv.gz'))
        sel=pd.read_csv(OUT/(tag+'_gates.csv'))
        sel=sel[(sel.cap==1)&(sel.price==.1)&(sel.method!='fixed')&(sel.environment!='August_new')]
        for opt in sel.itertuples():
            if opt.ref&opt.screen!=opt.screen: continue # protect against paying extra for non-nested panels
            q=tr[(tr.environment==opt.environment)&(tr.policy==opt.method)]
            assert len(q)==opt.n
            st=q[q.stopped==1]; S=len(st)
            if S==0: continue
            D=int((st.prediction!=st.reference).sum())
            delta=(st.ref_spend-st.spend).to_numpy()
            assert np.ptp(delta)<1e-9
            for pct in [5,10,15,20,25,30,40,50,60,70,80,90]:
                m=ceil(S*pct/100)
                fees=.1*delta[0]
                z=plan(S,D,m,fees)
                rows.append(dict(dataset=tag,environment=opt.environment,method=opt.method,N=len(q),
                      exits=S,D=D,m=m,pct=pct,price=.1,delta=delta[0],**z,
                      expected_relative_saving=z['pass_probability']*(S-m)*delta[0]/(len(q)*opt.ref_spend)))
    df=pd.DataFrame(rows)
    df.to_csv(OUT/'finite_batch.csv',index=False)
    print(df.query('pct==20').round(6).to_string(index=False))
if __name__=='__main__': main()
