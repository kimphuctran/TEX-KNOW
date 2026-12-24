"""Interval-marginal minimax value. Common joint law, including a search for a saddle endpoint."""
from pathlib import Path
from itertools import product
import numpy as np
from scipy.optimize import linprog
import csv
P=np.array([.25,.30,.45])
L=np.array([[.93,.08,.08],[.08,.89,.12],[.12,.18,.95],[.62,.58,.55]])
C=np.array([2,2,3,1]); lam=.01
X=np.array(list(product([0,1],repeat=4)))
def solve(width,endpoint=False):
    states=[s for s in product([-1,0,1],repeat=4) if C[np.array(s)!=-1].sum()<=4]
    idx={s:48+i for i,s in enumerate(states)}
    E=np.eye(48+len(states)+1)
    mass=E[:48].reshape(3,len(X),-1)
    A=[]; b=[]
    def add(x,y=0):
        A.append(x);b.append(y)
    for h in range(3):
        for j in range(4):
            q=mass[h,X[:,j]==1].sum(0)
            for sign in (-1,1):
                add(sign*q-P[h]*E[-1],sign*P[h]*L[j,h])
    for s in states:
        v=E[idx[s]]
        w=mass[:,np.all((X==s)|(np.array(s)==-1),axis=1)].sum(1)
        full=w.sum(0)
        for h in range(3): add(v-full+w[h])
        for j in range(4):
            plus=s[:j]+(1,)+s[j+1:]
            minus=s[:j]+(0,)+s[j+1:]
            if s[j]==-1 and plus in idx:
                add(v-lam*C[j]*full-E[idx[plus]]-E[idx[minus]])
    if endpoint: add(1.692*E[-1]-E[48],-.19368)
    res=linprog(-E[-1] if endpoint else -E[48],A_ub=A,b_ub=b,A_eq=mass.sum(1),b_eq=P,
                bounds=[(0,None)]*(len(E)-1)+([(0,.25)] if endpoint else [(width,width)]),
                method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    assert res.success and max(abs(res.eqlin.residual))<1e-8 and min(res.ineqlin.residual)>-1e-8
    return res.x[-1],res.x[48],res.x[:48].reshape(3,-1)/P[:,None]
if __name__=='__main__':
    d,v,K=solve(0,True)
    print('saddle endpoint',d,v);print(np.round(K,8),K@X)
    from fractions import Fraction as F
    print(F(d).limit_denominator(1000000))
    with open('results/minimax_bands.csv','w') as f:
        out=csv.writer(f);out.writerow(['delta','minimax','worst_T','gap_T','paired_vs_G'])
        for x in sorted([0,.001,.005,.01,.02,.05,.07,.08,.1,.12,.15,.16,.17,.18,.19,.20,.21,.23,.25,d]):
            t=.19368+1.692*x
            u=t-(.35650-.30*x-.45*min(x,.05)) if x<=.18 else None
            val=solve(x)[1]
            assert val<=t+1e-8
            if x<=d: assert abs(val-t)<1e-8
            out.writerow([x,val,t,max(0,t-val),u])
