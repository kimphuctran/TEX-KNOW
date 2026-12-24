"""Exact prior-space audit. Coordinates are barycentric, all arithmetic rational."""
from fractions import Fraction as F
from functools import lru_cache
import csv, json, os
from itertools import product
from pathlib import Path
C=(2,2,3,1)
E='YWCD'
L=tuple(tuple(F(x,100) for x in t) for t in ((93,8,8),(8,89,12),(12,18,95),(62,58,55)))
I=tuple(tuple(F(i==j) for j in range(3)) for i in range(3))
UNIT=(F(1),)*3
def mul(x,y): return tuple(a*b for a,b in zip(x,y))
def add(x,y): return tuple(a+b for a,b in zip(x,y))
def sub(x,y): return tuple(a-b for a,b in zip(x,y))
def scale(x,a): return tuple(a*b for b in x)
def dot(x,y): return x[0]*y[0]+x[1]*y[1]+x[2]*y[2]
def obs(w,i): return mul(w,L[i]),mul(w,sub(UNIT,L[i]))
def area(P): # twice Cartesian area = simplex fraction
    return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(P,P[1:]+P[:1])))
def clip(P,d): # p.d <= 0
    z=[dot(v,d) for v in P]
    if max(z)<=0:return P
    if min(z)>=0:return ()
    out=[]
    for j,v in enumerate(P):
        if z[j]*z[j-1]<0:
            s=z[j-1]/(z[j-1]-z[j])
            out.append(add(P[j-1],scale(sub(v,P[j-1]),s)))
        if z[j]<=0: out.append(v)
    return tuple(out)
def split(P,candidates):
    # First occurrence resolves coincident forms. Prune by a vertex test.
    forms={}
    for v,l in candidates:forms.setdefault(v,l)
    vals={u:tuple(dot(p,u) for p in P) for u in forms}
    keep=[]
    for v,a in vals.items():
        if not any(all(x<=y for x,y in zip(b,a)) for u,b in vals.items() if u!=v):
            keep.append(v)
    for v in keep:
        Q=P
        for u in keep:
            if u!=v: Q=clip(Q,sub(v,u))
            if not Q:break
        if Q: yield Q,v,forms[v]
def leaves(w):return [sub(w,mul(w,i)) for i in I]
def choices(b,U):return [i for i in U if C[i]<=b]
def cells(P,w,b,U,l,eps):
    A=[(v,(-1,k)) for k,v in enumerate(leaves(w))]
    for i in choices(b,U):
        a,d=obs(w,i)
        pay=scale(w,C[i]*l+eps)
        A.extend((add(pay,add(v,u)),(i,None)) for v,u in product(leaves(a),leaves(d)))
    for Q,_,(i,k) in split(P,A):
        if i<0:
            yield Q,leaves(w)[k],str(k)
        else:
            a,d=obs(w,i)
            rest=(b-C[i],tuple(j for j in U if j!=i),l,eps)
            for R,u,x in cells(Q,a,*rest):
                for S,v,y in cells(R,d,*rest):
                    yield S,add(scale(w,C[i]*l),add(u,v)),E[i]+'('+x+','+y+')'
def oracle(p,B,l):
    @lru_cache(None)
    def rec(w,b,U):
        A=list(leaves(w))
        for i in choices(b,U):
            a,d=obs(w,i)
            rest=b-C[i],tuple(j for j in U if j!=i)
            A.append(add(scale(w,C[i]*l),add(rec(a,*rest),rec(d,*rest))))
        return min(A,key=lambda v:dot(p,v))
    return rec(UNIT,B,tuple(range(4)))
def audit(B=4,l=F(1,100),eps=F(1,10**10),save=False):
    ask=lru_cache(None)(lambda p:oracle(p,B,l))
    thresholds=[F(0),F(1,100),F(5,100),F(10,100),F(15,100)]
    tail=[F(0)]*len(thresholds)
    n=parts=0
    worst=(F(-1),)
    total=mean=F(0)
    out=[]
    for P,g,tree in cells(I,UNIT,B,tuple(range(4)),l,eps):
        n+=1
        worst=max(worst,max((dot(p,sub(g,ask(p))),p,tree,g,ask(p),P) for p in P))
        # Recover optimal envelope locally by querying vertices of CURRENT pieces.
        witnesses=set(ask(p) for p in P)
        while True:
            regions=list(split(P,[(v,None) for v in sorted(witnesses)]))
            fresh={ask(p) for Q,v,_ in regions for p in Q if dot(p,ask(p))<dot(p,v)}
            if not fresh:break
            witnesses.update(fresh)
        for Q,v,_ in regions:
            parts+=1
            r=sub(g,v)
            total+=area(Q)
            assert all(dot(p,r)>=0 for p in Q)
            for j,t in enumerate(thresholds):
                if any(dot(p,r)>t for p in Q):
                    tail[j]+=area(clip(Q,sub(scale(UNIT,t),r)))
            for a,h in zip(Q[1:-1],Q[2:]):
                T=(Q[0],a,h)
                mean+=area(T)*sum(dot(p,r) for p in T)/3
            if save:out.append(dict(poly=Q,greedy=tree,regret=r,optimal=v))
    assert total==1
    if save:
        Path('results/regions.json').write_text(json.dumps(out,default=str))
        Path('results/certificate.json').write_text(json.dumps(dict(B=B,price=l,epsilon=eps,worst=worst,mean=mean,thresholds=thresholds,tail=tail),default=str,indent=2))
    ans=[B,float(l),float(eps),n,parts,ask.cache_info().currsize,float(mean),float(worst[0]),*[float(x) for x in tail]]
    print(ans,flush=True)
    if save:print(worst,flush=True)
    return ans
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    Path('results').mkdir(exist_ok=True)
    with open('results/geometry.csv','w') as f:
        writer=csv.writer(f)
        writer.writerow('B price epsilon cells pieces queries mean supremum gt0 gt01 gt05 gt10 gt15'.split())
        for b,c,e in [(4,1,1),(4,1,0),(4,0,1),(4,2,1),(4,3,1),(4,5,1),(4,10,1),(6,3,1)]+[(i,1,1) for i in (0,1,2,3,5,6,7,8)]:
            writer.writerow(audit(b,F(c,100),F(e,10**10),b==4 and c==1 and e==1))
            f.flush()
