"""One adverse joint law and exact lower bound, including randomized competitors."""
from geometry import F,L,C,E,product,lru_cache
from itertools import permutations
from experiment import run,models
p=(F(1,4),F(3,10),F(9,20))
def law(p):
    rows=[]
    for h in range(3):
        y,w,c,d=[v[h] for v in L]
        t=(min(y,w),min(y,w),max(F(0),y+w-1))[h]
        for a,b,u,v in product((0,1),repeat=4):
            q={(1,1):t,(1,0):y-t,(0,1):w-t,(0,0):1-y-w+t}[a,b]
            prob=p[h]*q*(c if u else 1-c)*(d if v else 1-d)
            if prob:rows.append((h,(a,b,u,v),prob))
    for h in range(3):
        for j in range(4):
            assert sum(r for k,x,r in rows if k==h and x[j])==p[h]*L[j][h]
    return rows
def robust_check(price,p=p):
    rows=law(p)
    def rec(rows,b,U):
        mass=sum(r for k,x,r in rows)
        err=mass-max(sum(r for k,x,r in rows if k==h) for h in range(3))
        scores={'stop':err}
        for j in U:
            if C[j]>b:continue
            scores[E[j]]=mass*price*C[j]+sum(min(rec([(k,x,r) for k,x,r in rows if x[j]==s],b-C[j],U-{j}).values()) for s in (1,0))
        return scores
    return rec(rows,4,set(range(4)))
if __name__=='__main__':
    for l in [F(0),F(1,100),F(21,2000),F(3895,33180)]:
        a=robust_check(l)
        print(l,{key:float(v) for key,v in a.items()})
    for i,j in permutations(range(3),2):
        q=list(p);q[i]+=F(1,280);q[j]-=F(1,280)
        ans=list(run(models[0],4,'.01',q))
        assert ans[-1]['tree']=='1(1,0(0,2))'
        assert ans[1]['tree']==('1(1,0(0,2))' if (i,j)==(1,2) else '2(2,1)')
        print(i,j,ans[-1]['exact'],min(robust_check(F(1,100),q).values()))
    for i,j in permutations(range(3),2):
        q=list(p);q[i]+=F(1,280);q[j]-=F(1,280)
        for l in [F(0),F(115,1000)]:
            wc=sum(q[k]*(e+l*(4-2*L[1][k])) for k,e in enumerate(map(F,['.15','.11','.20'])))
            assert min(robust_check(l,q).values())==wc
    for l in [F(0),F(3895,33180)]:
        assert min(robust_check(l).values())==F(1605,10000)+F(3318,1000)*l
    print('All saddle certificate vertices passed')
