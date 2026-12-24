"""Enumerate all single disclosure dependencies, holding panel output laws fixed.

As in policy_replay, the fitted DP uses integer weights. At B=1 any
prerequisite closure fits. We compare the two optimal loss numerators
with the extra information cost plus a unit-loss allowance for overflow.
"""
import numpy as np
from itertools import product, permutations
from rdflib import RDF
import pandas as pd
from ontology import TK, Catalog, read_graph, catalog
from team import Team, SEED
from release_audit import audit
import experiment as exp
from policy_replay import singleton_outputs

def run():
    data=exp.textile(None)
    train,val,hold=next(exp.splits('knit',data))
    x,k=singleton_outputs(data,train)
    y=data['y']
    ix=tuple(x[hold['August']].T)
    Y=y[hold['August']]
    base=catalog()
    cap,price=base.cap,base.price
    assert cap==1
    d=Team(x[val],y[val],k,data['cost'],cap,price,base).d
    tuples=list(product(range(k),repeat=d.n))
    def mass(where):
        return sum(d.mass[s] for s in tuples if where[s])
    assert mass(np.ones((k,)*d.n,dtype=bool))==d.den
    def numerator(policy):
        # Collapse complete assignments to the unique partial histories
        # at which this deterministic decision rule stops.
        leaves=set()
        for s in tuples:
            mask=int(policy['masks'][s])
            z=tuple(a if (mask>>j)&1 else k for j,a in enumerate(s))
            leaves.add((mask,z))
        assert len(leaves)==policy['leaves'] and sum(d.mass[z] for _,z in leaves)==d.den
        return sum(d.stop[z]+d.mass[z]*int(1000*price)*d.spend[mask] for mask,z in leaves)
    rows=[]
    for cap in (base.cap,.5):
        u=d.plan(cap,price,base)['dp']
        v0=numerator(u)
        assert v0/d.scale==u['nominal_J']
        for i,j in permutations(range(d.n),2):
            g=read_graph()
            a,b=[base.panels[q]['id'] for q in (i,j)]
            # Replace the example rule with the edge under study.
            g.remove((TK.Ordered,TK.hasRule,None))
            edge=TK['edge_'+a+'_'+b]
            g.add((TK.Ordered,TK.hasRule,edge))
            g.add((edge,RDF.type,TK.Prerequisite))
            g.add((edge,TK.beforePanel,TK[a]))
            g.add((edge,TK.afterPanel,TK[b]))
            graph=Catalog(g,'ordered')
            plans=d.plan(cap,price,graph)
            w,r=plans['dp'],plans['greedy']
            must_add=(u['masks']&(1<<j)!=0)&(u['masks']&(1<<i)==0)
            extra_mass=mass(must_add)
            closure=u['masks']|(must_add.astype(int)<<i)
            sizes=np.array(d.spend)
            overflow=mass(sizes[closure]>cap*d.total)
            # One added panel. At the half cap only paths with spare room
            # can pay the extra unit. Otherwise the loss increase is at most 1.
            assert d.c==[1,1,1,1] and cap*d.total==int(cap*d.total)
            upper=int(price*1000)*d.c[i]*(extra_mass-overflow)+1000*d.total*overflow
            v1=numerator(w)
            assert v1/d.scale==w['nominal_J'] and 0<=v1-v0<=upper
            outcomes=audit(Y,w['pred'][ix],r['pred'][ix],w['cost'][ix],r['cost'][ix],
                           price=price,frac=.25,alpha=base.alpha,tau=base.tau,seed=SEED)
            rows.append(dict(cap=cap,before=a,after=b,overflow=overflow/d.den,affected_mass=extra_mass/d.den,
                    increment=(v1-v0)/d.scale,upper_bound=upper/d.scale,
                    exact_increment=int(v1-v0),exact_bound=int(upper),scale=int(d.scale),
                    tight=bool(upper==v1-v0),identical_labels=np.array_equal(u['pred'],w['pred']),
                    closure_match=np.array_equal(w['masks'],u['masks']|(must_add.astype(int)<<i)),
                    changes=int((u['pred'][ix]!=w['pred'][ix]).sum()),
                    errors=int((Y!=w['pred'][ix]).sum()),mean_cost=w['cost'][ix].mean(),
                    greedy_errors=int((Y!=r['pred'][ix]).sum()),new_errors=outcomes['harm'],
                    corrected=outcomes['benefit']))
    frame=pd.DataFrame(rows)
    print(frame.round(7).to_string(index=False))
    frame.to_csv(exp.OUT/'ontology_edges.csv',index=False)

if __name__=='__main__':run()
