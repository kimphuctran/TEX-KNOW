"""Paired, descriptive sensitivity analysis, with entire August production days resampled."""
from experiment import textile,OUT
from policy_replay import singleton_outputs,Design
import numpy as np
import pandas as pd
from pathlib import Path
import itertools
def main():
    d=textile(Path('input')); b=d['block']; y=d['y']; x,k=singleton_outputs(d,b==6)
    design=Design(x[b==7],y[b==7],k,d['cost'])
    plan=design.plan(1,.1)
    results=[]; daily=[]
    for group,mask in [('August',b==8),('August_new',d['novel'])]:
        ds=d['days'][mask]
        days=np.unique(ds); n=len(days)
        idx=tuple(x[mask].T)
        def values(m):
            a=plan[m]; return (a['pred'][idx]!=y[mask])+.10*a['cost'][idx]
        for base in ['greedy','fixed']:
            z=values('dp')-values(base)
            nz=np.array([sum(ds==i) for i in days])
            sums=np.array([z[ds==i].sum() for i in days])
            for i,num,t in zip(days,nz,sums):daily.append((group,base,i,num,t))
            for length in (1,3,7):
                rng=np.random.default_rng(20261224+length)
                offsets=rng.integers(0,n,(20000,(n+length-1)//length))
                draw=((offsets[:,:,None]+np.arange(length))%n).reshape(20000,-1)[:,:n]
                gaps=sums[draw].sum(1)/nz[draw].sum(1)
                lo,hi=np.quantile(gaps,[.025,.975])
                results.append(dict(split=group,base=base,block=length,records=len(z),days=n,
                   gap=z.mean(),lower=lo,upper=hi,days_better=sum(sums< -1e-10),days_worse=sum(sums>1e-10)))
    df=pd.DataFrame(results);df.to_csv(OUT/'day_sensitivity.csv',index=False)
    print(df.to_string(index=False))
    pd.DataFrame(daily,columns=['split','base','day','n','sum_delta']).to_csv(OUT/'day_gaps.csv',index=False)
if __name__=='__main__':main()
