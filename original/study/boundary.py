"""Upper certificate allowing ALL greedy ties, even isolated ones. B=4."""
from geometry import *
def closed(P,d):
    z=[dot(v,d) for v in P]
    if min(z)>0:return ()
    if min(z)==0:return tuple(v for v,t in zip(P,z) if t==0)
    return clip(P,d)
def weak(P,A):
    for v,l in A:
        Q=P
        for u,_ in A:
            Q=closed(Q,sub(v,u))
            if not Q:break
        if Q:yield Q,v,l
def allcells(P,w,b,U,l,eps):
    A=[(v,(-1,k)) for k,v in enumerate(leaves(w))]
    for i in choices(b,U):
        a,d=obs(w,i)
        pay=scale(w,C[i]*l+eps)
        A.extend((add(pay,add(v,u)),(i,None)) for v,u in product(leaves(a),leaves(d)))
    for Q,_,(i,k) in weak(P,A):
        if i<0:yield Q,leaves(w)[k],str(k)
        else:
            a,d=obs(w,i)
            rest=(b-C[i],tuple(j for j in U if j!=i),l,eps)
            for R,u,x in allcells(Q,a,*rest):
                for S,v,y in allcells(R,d,*rest):
                    yield S,add(scale(w,C[i]*l),add(u,v)),E[i]+'('+x+','+y+')'
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    l=F(1,100)
    ask=lru_cache(None)(lambda p:oracle(p,4,l))
    rows=[(dot(p,sub(g,ask(p))),p,t) for P,g,t in allcells(I,UNIT,4,tuple(range(4)),l,F(1,10**10)) for p in P]
    print('Weak-cell vertex entries',len(rows),'unique priors',ask.cache_info().currsize)
    print(set(t for r,p,t in rows if r==max(rows)[0]),max(rows))
    assert max(rows)[0]==F(172867,948500)
