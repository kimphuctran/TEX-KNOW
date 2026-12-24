"""Exact endpoint witnesses for the textile game with marginal misspecification."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv
L=[list(map(lambda x:F(x,100),row)) for row in [[93,8,8],[8,89,12],[12,18,95],[62,58,55]]]
P=(F(1,4),F(3,10),F(9,20))
C=(2,2,3,1)
a=F(8141,47100); b=F(129,500); r=F(877,12450)
def T(t):return F('.19368')+F('1.692')*t
def G(t):return F('.3565')+F('.75')*t
def worst_gap(t):return T(t)-F('.3565')+F('.30')*t+F('.45')*min(t,F('.05'))
assert T(a)==G(a) and G(b)==F('.55') and worst_gap(r)==0
witness={
 a:(942000,[(57190,0,0,0,49800,68965,59545,0),(67435,0,115451,28260,0,12497,0,58957),(0,192582,0,124137,94464,12717,0,0)]),
 b:(10000,[(820,0,0,0,362,945,373,0),(379,0,1307,300,0,725,0,289),(0,1413,0,1607,1386,0,0,94)])}
def joint(t):
    if not t:
        for h,p in enumerate(P):
            y,w,c,d=(q[h] for q in L)
            z=[F('.08'),F('.08'),F(0)][h]
            for i,j,u,v in product((0,1),repeat=4):
                prob=p*[1-y-w+z,w-z,y-z,z][2*i+j]*(c if u else 1-c)*(d if v else 1-d)
                yield h,(i,j,u,v),prob
    else:
        den,counts=witness[t]
        for h,row in enumerate(counts):
            for x,num in zip(product((0,1),repeat=3),row):
                for v in [0,1]:
                    yield h,x+(v,),F(num,2*den)

def scores(rows,budget=4,U=range(4)):
    m=sum(w for h,x,w in rows)
    d=dict(stop=m-max(sum(w for h,x,w in rows if h==a) for a in range(3)))
    for i in U:
        if C[i]<=budget:
            d['YWCD'[i]]=m*F(C[i],100)+sum(min(scores([a for a in rows if a[1][i]==v],budget-C[i],set(U)-{i}).values()) for v in [0,1])
    return d

def check(t):
    rows=list(joint(t))
    assert len(rows)==48 and min(q for _,_,q in rows)>=0
    for h in range(3):
        assert sum(q for j,_,q in rows if j==h)==P[h]
        for i in range(4):
            q=sum(q for j,x,q in rows if j==h and x[i])/P[h]
            assert abs(q-L[i][h])<=t
    ans=scores(rows)
    assert min(ans.values())==min(T(t),G(t),F('.55'))
    tree=sum(q*((h!=(1 if x[1] else (0 if x[0] else 2)))+F(4-2*x[1],100)) for h,x,q in rows)
    greedy=sum(q*((h!=(2 if x[2] else 1))+F(3,100)) for h,x,q in rows)
    if t<=a: assert tree==T(t)
    if t>=a: assert greedy==G(t)
    print(t,ans)
    return dict(delta=t,**ans,value=min(ans.values()),imaging=tree,coupon=greedy)
if __name__=='__main__':
    rows=list(map(check,[F(0),a,b]))
    out=Path('results')
    out.mkdir(exist_ok=True)
    with (out/'rational_witness.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
