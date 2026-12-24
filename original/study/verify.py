"""Cross-language, rational geometry and price-boundary regression checks."""
from experiment import run,models,ROOT,F,csv,json
from geometry import dot,area,oracle,sub,I,UNIT,scale,add,clip
import subprocess,os
os.chdir(ROOT)
js="""const {models,engine}=require('../site/model')
let rows=[]
for (const m of models)for(let b=0;b<=8;b++)for(const price of [0,.01,.03,.05,.1])for(const mode of ['greedy','dp']){
 const a=engine(m,m.prior).solve(m.prior,b,price,[],mode).root
 rows.push([a.error,a.cost,a.J])
}
console.log(JSON.stringify({models,rows}))"""
obj=json.loads(subprocess.check_output(['node','-e',js]))
assert obj['models']==models
r=list(csv.DictReader(open('results/policies.csv')))
target=[row for row in r[:-8] if row['policy'] in ['greedy','dp']]
assert len(target)==len(obj['rows'])==450
for a,b in zip(target,obj['rows']):
    assert max(abs(float(a[f])-v) for f,v in zip(['error','cost','J'],b))<1e-11,(a,b)
for a in range(0,1801,3):
    l=F(a,10000)
    m=list(run(models[0],4,l))
    d=F(15478,100000)+F(3318,1000)*l
    assert F(m[-1]['exact'])==min(F(11,20),d)
    assert F(m[1]['exact'])==(F(3265,10000)+3*l if l<F(21,2000) else d if l<F(213,2000) else F(11,20))
for l in [F(941,7900),F(21,2000),F(213,2000)-F(1,2*10**10)]:
    print('price boundary',l,[a['exact'] for a in run(models[0],4,l) if a['policy'] in ('dp','greedy')])
def polygon(r):return [tuple(map(F,v)) for v in r['poly']]
regions=json.load(open('results/regions.json'))
assert sum(area(polygon(r)) for r in regions)==1
for row in regions:
    P=polygon(row)
    u=tuple(sum(a)/len(P) for a in zip(*P))
    vals=list(run(models[0],4,'.01',list(u)))
    assert F(vals[1]['exact'])-F(vals[-1]['exact'])==dot(u,tuple(map(F,row['regret'])))
    assert vals[1]['tree'].translate(str.maketrans('0123','YWCD'))==row['greedy'].translate(str.maketrans('0123','YWCD'))
    for v in P:assert dot(v,tuple(map(F,row['optimal'])))==dot(v,oracle(v,4,F(1,100)))
def orient(P):
    return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(P,P[1:]+P[:1]))
def inward(a,b):
    # Negative cross product for counterclockwise edges
    return tuple((b[1]-a[1])*(x[0]-a[0])-(b[0]-a[0])*(x[1]-a[1]) for x in I)
for i,r in enumerate(regions):
    P=polygon(r)
    if orient(P)<0:P=P[::-1]
    for s in regions[:i]:
        Q=polygon(s)
        for a,b in zip(P,P[1:]+P[:1]):
            Q=clip(Q,inward(a,b))
            if not Q:break
        assert not area(Q)
print('450 cross-language evaluations, 601 prices, 44 polygon interiors and all vertex values passed. No positive-area overlaps.')
