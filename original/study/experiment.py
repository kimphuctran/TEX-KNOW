"""Finite expectations. All evaluations rational except ranking by mutual information."""
from fractions import Fraction as F
import csv, json, os, math
from pathlib import Path
from functools import lru_cache
from itertools import combinations
ROOT=Path(__file__).resolve().parent
models=json.loads((ROOT/'models.json').read_text())
modes=['stop','greedy','ratio','entropy','random','fixed','two','dp']
def run(model,B,price,prior=None):
    c=model['cost']
    ll=[[round(v*100) for v in x] for x in model['L']]
    p=tuple(map(lambda z:F(str(z)),prior or model['prior']))
    assert sum(p)==1 and min(p)>=0
    lam=F(str(price))
    assert lam>=0 and B>=0
    eps=F(1,10**10)
    def entropy(q):return -sum(float(t)*math.log2(float(t)) for t in (q,1-q) if t)
    # e, c, expected number of tests, expected sum of Brier scores, root, tree
    def objective(a):return a[0]+lam*a[1]
    def mixture(rows,probs):return tuple(sum(w*a[i] for w,a in zip(probs,rows)) for i in range(4))
    @lru_cache(None)
    def rec(p,b,U,mode):
        stop=(1-max(p),F(0),F(0),F(0),'-',str(p.index(max(p))))
        A=[i for i in U if c[i]<=b]
        if mode=='stop' or not A:return stop
        def step(i,m):
            a=tuple(v*F(x,100) for v,x in zip(p,ll[i]))
            q=sum(a)
            rest=(b-c[i],tuple(j for j in U if j!=i),m)
            x=rec(tuple(v/q for v in a),*rest)
            y=rec(tuple((v-w)/(1-q) for v,w in zip(p,a)),*rest)
            e,k,n,s=mixture([x,y],[q,1-q])
            return (e,k+c[i],n+1,s+q*(1-q),str(i),f'{i}({x[5]},{y[5]})')
        if mode=='dp' or mode=='one':
            return min([stop]+[step(i,'dp' if mode=='dp' else 'stop') for i in A],key=objective)
        if mode=='fixed':return step(A[0],'fixed')
        if mode=='random':
            return (*mixture([step(i,mode) for i in A],[F(1,len(A))]*len(A)),'*','uniform')
        if mode=='entropy':
            def info(i):
                t=[F(x,100) for x in ll[i]]
                return (entropy(sum(a*r for a,r in zip(t,p)))-sum(float(r)*entropy(a) for a,r in zip(t,p)))/c[i]
            return step(max(A,key=info),mode)
        score={i:stop[0]-objective(step(i,'one' if mode=='two' else 'stop')) for i in A}
        i=max(A,key=lambda j:score[j]/(c[j] if mode=='ratio' else 1))
        return step(i,mode) if score[i]>(eps if mode!='two' else 0) else stop
    U=tuple(range(len(c)))
    for m in modes:
        if m=='fixed':
            a=min((rec(p,B,S,m) for n in range(len(U)+1) for S in combinations(U,n) if sum(c[i] for i in S)<=B),key=objective)
        else:a=rec(p,B,U,m)
        yield dict(domain=model['id'],prior='/'.join(map(str,map(float,p))),budget=B,price=float(lam),policy=m,error=float(a[0]),cost=float(a[1]),J=float(objective(a)),tests=float(a[2]),brier=float(a[3]/a[2]) if a[2] else '',defer_at_root=int(a[4]=='-'),root=a[4],tree=a[5],exact=str(objective(a)))
if __name__=='__main__':
    os.chdir(ROOT)
    Path('results').mkdir(exist_ok=True)
    rows=[]
    for model in models:
        for B in range(9):
            for l in ['0','0.01','0.03','0.05','0.10']:
                rows.extend(run(model,B,l))
    rows.extend(run(models[0],6,'0.03',[.40,.35,.25]))
    with open('results/policies.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    for r in rows:
        if r['budget']==4 and r['price']==.01 and (r['domain']=='textile' or r['policy'] in ['dp','greedy','fixed']):
            print(*[r[k] for k in ('domain','policy','error','cost','J','brier','tree')])
    for m in modes:
        d=[r['J']-s['J'] for r,s in zip(rows[modes.index(m):-1:8],rows[7:-8:8])]
        print(m,len(d),sum(d)/len(d),max(d),sum(x>1e-10 for x in d))
