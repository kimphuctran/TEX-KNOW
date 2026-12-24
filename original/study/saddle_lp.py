"""Static coupling adversary. Small dense LP, numerical corroboration only."""
from experiment import models,ROOT,csv
from itertools import product
from scipy.optimize import linprog
import numpy as np
def minimax(m,B,price):
    p=np.asarray(m['prior']);L=np.array(m['L']);c=np.array(m['cost'])
    n,k=L.shape
    outcomes=np.array(list(product([0,1],repeat=n)))
    N=k*len(outcomes)
    states=[s for s in product([-1,0,1],repeat=n) if sum(c[j] for j,t in enumerate(s) if t!=-1)<=B]
    ix={s:N+i for i,s in enumerate(states)}
    eye=np.eye(N+len(states))
    mass=eye[:N].reshape(k,len(outcomes),-1)
    eq=[];rhs=[];ine=[]
    for h in range(k):
        eq.append(mass[h].sum(0));rhs.append(p[h])
        for j in range(n):
            eq.append(mass[h,outcomes[:,j]==1].sum(0));rhs.append(p[h]*L[j,h])
    for s in states:
        v=eye[ix[s]]
        weights=mass[:,np.all((outcomes==s)|(np.array(s)==-1),axis=1)].sum(1)
        full=weights.sum(0)
        for a in range(k):ine.append(v-full+weights[a])
        for j in range(n):
            plus=s[:j]+(1,)+s[j+1:]
            minus=s[:j]+(0,)+s[j+1:]
            if s[j]==-1 and plus in ix:
                ine.append(v-price*c[j]*full-eye[ix[plus]]-eye[ix[minus]])
    res=linprog(-eye[N],A_ub=ine,b_ub=np.zeros(len(ine)),A_eq=eq,b_eq=rhs,method='highs')
    assert res.success and max(abs(res.eqlin.residual))<1e-8 and min(res.ineqlin.residual)>-1e-8
    return -res.fun,len(states),len(ine)
if __name__=='__main__':
    with open(ROOT/'results'/'robust.csv','w') as f:
        out=csv.writer(f);out.writerow(['domain','budget','price','minimax','states','inequalities'])
        for m in models:
            for l in [0,.01,.03,.10,.12]:
                v=minimax(m,4,l)
                out.writerow([m['id'],4,l,*v])
                if l==.01:print(m['id'],v)
                if m==models[0]:assert abs(v[0]-min(.55,.1605+3.318*l))<1e-8
