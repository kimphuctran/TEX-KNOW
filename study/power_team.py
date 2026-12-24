"""Probability of passing a fixed audit, using complete retrospective counts.

This diagnostic cannot be used to increase the audit until it passes.
"""
from release_audit import _upper
from math import comb
from fractions import Fraction as F
import pandas as pd
from pathlib import Path
import sys
def probability(n,m,q,h,b,cost_term,tau=.02):
    # The complete log contains h harms, b benefits, and w disagreements
    # on which both policies were wrong. Sample without replacement.
    w=m-h-b
    assert min(h,b,w)>=0
    bounds=[_upper(m,q,z,F(1,40)) for z in range(q+1)]
    passed=total=0
    for x in range(max(0,q-m+h),min(q,h)+1):
        for z in range(max(0,q-x-w),min(q-x,b)+1):
            mass=comb(h,x)*comb(b,z)*comb(w,q-x-z)
            u=bounds[x];l=m-bounds[q-z]
            total+=mass
            if (u-l)/n+cost_term<0 and u/n<=tau:passed+=mass
    assert total==comb(m,q)
    return passed/total
if __name__=='__main__':
    suffix='_knit' if '--knit-only' in sys.argv else ''
    root=Path(__file__).resolve().parent/'results'
    a=pd.read_csv(root/('release'+suffix+'.csv'))
    a['pass_probability']=[probability(r.n,r.m,r.q,r.harm,r.benefit,r.cost_term) for r in a.itertuples()]
    z=a[a.frac==1]
    assert (z.pass_probability==z.eligible).all()
    print(a[a.environment=='August'][['actor','frac','q','upper_gap','pass_probability']])
    a.to_csv(root/('audit_power'+suffix+'.csv'),index=False)
