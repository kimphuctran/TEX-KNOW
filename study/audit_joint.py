"""Finite-log tests of new errors and priced improvement under random audit.

The pass decision uses the disagreement count, the cost term and the audited
labels only. Conditional single-look probabilities and threshold comparisons
are integer exact. Full counts are used retrospectively for operating curves.
The scheduled procedure samples one permutation without replacement, looks
only at its specified prefixes and stops on a pass or at the final census.
It is not a continuous-monitoring guarantee.
"""
from functools import lru_cache
from fractions import Fraction as F
from math import ceil, comb
from pathlib import Path
import csv
import numpy as np
from release_audit import _upper

OUT = Path(__file__).resolve().parent / 'results'
ALPHA = F(1,20)
TAU = F(1,50)
METHODS = ('old_split_bounds', 'joint_test')


@lru_cache(maxsize=3)
def pascal(n):
    rows = [(1,)]
    for _ in range(n):
        r = rows[-1]
        rows.append((1,)+tuple(x+y for x,y in zip(r,r[1:]))+(1,))
    return rows


def multiplicities(h, b, w, q):
    """Yield the trivariate hypergeometric cells with their integer masses."""
    C = pascal(h+b+w)
    for x in range(max(0,q-b-w), min(h,q)+1):
        for y in range(max(0,q-x-w), min(b,q-x)+1):
            yield x, y, C[h][x]*C[b][y]*C[w][q-x-y]


def score_mass(C, h, b, w, q, t):
    """Number of q-subsets of the remaining population scoring exactly t."""
    if abs(t)>q or q<0 or q>h+b+w:
        return 0
    # Benefits y=x-t and neutral draws z=q-2x+t.
    lo=max(0,t,(q+t-w+1)//2)
    hi=min(h,b+t,(q+t)//2)
    ch, cb, cw = C[h], C[b], C[w]
    return sum(ch[x]*cb[x-t]*cw[q-2*x+t] for x in range(lo,hi+1))


@lru_cache(maxsize=4096)
def first_tail(M,q,c):
    """Initial boundary h-b=c with at most one neutral population member."""
    w=(M-c)%2
    h=(M-w+c)//2
    b=M-w-h
    dist=[0]*(2*q+1)
    for x,y,mass in multiplicities(h,b,w,q):
        dist[x-y+q]+=mass
    for i in range(1,len(dist)):
        dist[i]+=dist[i-1]
    assert dist[-1]==comb(M,q)
    return h,b,w,dist


@lru_cache(maxsize=100000)
def gap_count(M,q,c,t):
    """Supremum of count(T <= t) under h-b >= c. T = X_h - X_b.

    Populations with score above c can be lowered one unit at a time by
    replacing a harm with a neutral, or a neutral with a benefit. For
    -M <= c <= M it suffices to search h-b=c. Replacing a harm/benefit
    pair by two neutrals updates the lower tail through two point masses
    of the shared remaining population. Each step costs O(q) at most.
    """
    if not 0<=q<=M:
        raise ValueError('Invalid sample size')
    if c>M or t < -q:
        return 0
    if c<=-M or t>=q:
        return comb(M,q)
    h,b,w,dist=first_tail(M,q,c)
    total=best=dist[t+q]
    C=pascal(M)
    while min(h,b)>0:
        h-=1
        b-=1
        total+=score_mass(C,h,b,w,q-1,t)-score_mass(C,h,b,w,q-1,t+1)
        w+=2
        best=max(total,best)
    return best


def harm_count(M,q,k,x):
    """Supremum of count(X_h <= x) under h >= k."""
    if k>M or x<0:
        return 0
    if x>=q or k<=0:
        return comb(M,q)
    C=pascal(M)
    return sum(C[k][j]*C[M-k][q-j] for j in range(max(0,q-M+k),min(k,x)+1))


def critical(M,q,k,c,level):
    """Largest accepted sample harm and largest accepted signed difference."""
    cap=comb(M,q)*level.numerator//level.denominator
    x=q
    while x>=0 and harm_count(M,q,k,x)>cap:
        x-=1
    t=q
    if -M<c<=M:
        # A single boundary is a cheap upper bound on the critical score.
        dist=first_tail(M,q,c)[-1]
        while t>=-q and dist[t+q]>cap:
            t-=1
    while t>=-q and gap_count(M,q,c,t)>cap:
        t-=1
    assert harm_count(M,q,k,x)<=cap and gap_count(M,q,c,t)<=cap
    assert x==q or harm_count(M,q,k,x+1)>cap
    assert t==q or gap_count(M,q,c,t+1)>cap
    return x,t


def rules(M,q,k,c,alpha):
    upper=np.array([_upper(M,q,x,alpha/2) for x in range(q+1)])
    xlim,tlim=critical(M,q,k,c,alpha)

    def old(x,y):
        return (upper[x]<k) & (upper[x]+upper[q-y]-M<c)

    def joint(x,y):
        return (x<=xlim) & (x-y<=tlim)

    return {METHODS[0]:old, METHODS[1]:joint}, (xlim,tlim)


def schedule(M,h,b,looks,plans,method):
    """Numerical forward recursion on survivor probabilities, without redraws."""
    w=M-h-b
    x,z=np.ogrid[:h+1,:w+1]
    alive=np.zeros((h+1,w+1))
    alive[0,0]=1.
    passed=expected=0.
    records=[]
    for q in range(max(looks)+1):
        y=q-x-z
        if q in looks:
            mask=plans[q][method](x.clip(max=q), y.clip(0,q)) & (y>=0) & (y<=b)
            hit=alive[mask].sum()
            alive[mask]=0.
            passed+=hit
            expected+=q*hit
            records.append(dict(method=method,q=q,first_pass=float(hit),
                                cumulative_pass=float(passed),remain=float(alive.sum())))
            assert abs(float(passed+alive.sum())-1)<1e-10
        if q==max(looks):
            break
        # The next label is drawn conditionally on all earlier labels.
        nxt=alive*(b-y)
        nxt[1:]+=alive[:-1]*(h-x[:-1])
        nxt[:,1:]+=alive[:,:-1]*(w-z[:,:-1])
        alive=nxt/(M-q)
    return records,float(expected+M*alive.sum())


def study():
    with (OUT/'paired_audit.csv').open() as f:
        rows=[r for r in csv.DictReader(f) if r['candidate']=='A1' and r['reference'] in ('G1','L0','P0')]
    assert len(rows)==3
    fixed, scheduled, looks_out=[],[],[]
    for row in rows:
        ref=row['reference']
        N,M,q0,h,b,x0,y0=map(int,(row[k] for k in ('n','m','q','harm','benefit','sample_harm','sample_benefit')))
        k=int(N*TAU)+1
        # Each panel costs one quarter and price is 0.1. Reconstruct the
        # exact total cost difference in multiples of 1/40 on the log.
        units=F(row['cost_term'])*N*40
        assert abs(units-round(units))<F(1,10**8)
        cost=F(round(units),40)
        c=ceil(-cost)
        truth=h<k and h-b<c
        assert truth==(row['census_eligible']=='True')
        looks=[ceil(M*t) for t in (F(1,10),F(1,4),F(1,2))]
        assert q0==looks[1] and len(set(looks))==3
        plans={}
        for q in looks:
            decisions,(xlim,tlim)=rules(M,q,k,c,ALPHA)
            den=comb(M,q)
            pm={method:0 for method in METHODS}
            total=0
            for x,y,mass in multiplicities(h,b,M-h-b,q):
                total+=mass
                for method in METHODS:
                    if decisions[method](x,y):
                        pm[method]+=mass
            assert total==den
            sm=sb=ph=pg=po=pj=''
            if q==q0:
                sm,sb=x0,y0
                ph=harm_count(M,q,k,x0)/den
                pg=gap_count(M,q,c,x0-y0)/den
                po=bool(decisions[METHODS[0]](x0,y0))
                pj=bool(decisions[METHODS[1]](x0,y0))
                assert po==(row['eligible']=='True')
                assert abs(pm[METHODS[0]]/den-float(row['pass_probability']))<1e-12
            fixed.append(dict(reference=ref,N=N,M=M,q=q,harm_null_min=k,gap_null_min=c,
                true_h=h,true_b=b,census_pass=truth,alpha=float(ALPHA),
                critical_harm=xlim,critical_score=tlim,sample_harm=sm,sample_benefit=sb,
                p_harm=ph,p_gap=pg,pass_old=po,pass_joint=pj,
                prob_old=pm[METHODS[0]]/den,prob_joint=pm[METHODS[1]]/den))
            plans[q]=rules(M,q,k,c,ALPHA/len(looks))[0]
        for method in METHODS:
            traj,exp=schedule(M,h,b,looks,plans,method)
            for record in traj:
                looks_out.append(dict(reference=ref,level='1/60',**record))
            interim=traj[-1]['cumulative_pass']
            if not truth:
                assert interim<=float(ALPHA)+1e-10
            scheduled.append(dict(reference=ref,method=method,M=M,
                looks='/'.join(map(str,looks+[M])),level_per_interim='1/60',
                census_pass=truth,prob_pass_before_census=interim,
                prob_pass_by_census=1. if truth else interim,expected_labels=exp))
    return fixed,scheduled,looks_out


def exhaustive():
    """Check all null boundaries, levels and sample sizes for small populations."""
    cases=score_checks=0
    worst=F()
    for M in range(10):
        for q in range(M+1):
            den=comb(M,q)
            cells={(h,b):list(multiplicities(h,b,M-h-b,q))
                   for h in range(M+1) for b in range(M-h+1)}
            for c in range(-M-1,M+2):
                for t in range(-q-1,q+1):
                    brute=max((sum(v for x,y,v in pop if x-y<=t)
                               for (h,b),pop in cells.items() if h-b>=c),default=0)
                    assert gap_count(M,q,c,t)==brute
                    score_checks+=1
                for k in (1,M//2+1,M+1):
                    for alpha in (F(1,20),F(1,5)):
                        xlim,tlim=critical(M,q,k,c,alpha)
                        for (h,b),pop in cells.items():
                            if h<k and h-b<c:
                                continue
                            bad=sum(v for x,y,v in pop if x<=xlim and x-y<=tlim)
                            risk=F(bad,den)
                            assert risk<=alpha
                            if alpha==F(1,20):
                                worst=max(worst,risk)
                            cases+=1
    return dict(max_M=9,tail_checks=score_checks,null_verdict_checks=cases,
                largest_false_pass_at_five_percent=float(worst))


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    checks=exhaustive()
    fixed,sched,looks=study()
    for name,rows in [('fixed',fixed),('schedule',sched),('looks',looks),('checks',[checks])]:
        with (OUT/f'audit_joint_{name}.csv').open('w',newline='') as f:
            writer=csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    print(checks)
    for row in fixed:
        if row['sample_harm']!='':
            print(row)
    for row in sched:
        print(row)


if __name__=='__main__':
    main()
