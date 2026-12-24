"""One disclosure prerequisite, same planning data and outcome channels.

Run from study/ after the base team tables. Only aggregates and synthetic
input traversals are exported. No order-level record is written.
"""
import json
from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd
import experiment as exp
from policy_replay import singleton_outputs
from team import Team, SEED
from release_audit import audit
from ontology import catalog

OUT=exp.OUT
ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'web' if (ROOT/'web/team.html').exists() else ROOT

def trace_check(nodes,k,graph,labels,spend):
    visited=set()
    for obs in product(range(k),repeat=len(graph.panels)):
        pos=0
        used=0
        while True:
            visited.add(pos)
            node=nodes[pos]
            assert node['s']==[z if used>>j&1 else -1 for j,z in enumerate(obs)]
            spent=sum(p['cost'] for j,p in enumerate(graph.panels) if used>>j&1)
            assert graph.closed(used) and spent<=graph.cap
            for j,p in enumerate(graph.panels):
                ok=graph.ready(used,j) and spent+p['cost']<=graph.cap
                assert (node['scores'][j+1] is not None)==ok
            for owner,bid in zip('AB',node['proposals']):
                assert bid==-1 or (graph.owners[bid]==owner and node['scores'][bid+1] is not None)
            a=node['action']
            if a<0:
                assert node['label']==labels[obs] and spent==spend[obs]
                break
            assert graph.ready(used,a)
            pos=node['children'][obs[a]]
            used|=1<<a
    assert len(visited)==len(nodes)

def encode(x):
    return json.loads(json.dumps(x,default=lambda v:v.item(),allow_nan=False))

def run():
    data=exp.textile(None)
    y=data['y']
    train,val,hold=next(exp.splits('knit',data))
    test=hold['August']
    assert not (train&val|train&test|test&val).any()
    x,k=singleton_outputs(data,train)
    ix=tuple(x[test].T)
    Y=y[test]
    rows=[]; scenarios={}; pairs={}; metrics={}
    for mode in ('base','ordered'):
        graph=catalog(mode)
        cap,price=graph.cap,graph.price
        env=Team(x[val],y[val],k,data['cost'],cap,price,graph)
        plans=env.d.plan(cap,price,graph)
        if mode=='base':
            unmasked=env.d.plan(cap,price)
            for name,p in plans.items():
                assert all(np.array_equal(a,unmasked[name][key]) for key,a in p.items())
        assert env.active.sum()==plans['dp']['states']
        f=int(env.feas[env.active,1:].sum())
        metrics[mode]=dict(histories=int(env.active.sum()),purchases=f)
        learned=env.train()
        ref=plans['greedy']
        r,cr=ref['pred'][ix],ref['cost'][ix]
        scenarios[mode]={}
        for name,t in [('greedy',None),('team',learned),('repair',env.repair(learned)),
                       ('solo',env.train(solo=True)),('dp',None)]:
            if t is None:
                obj=plans[name]
                pred,cost,first=obj['pred'],obj['cost'],obj['first']
            else:
                obj=t
                pred,cost,nodes=env.compile(t,explain=True)
                first=nodes[0]['action']
                if name!='solo':
                    trace_check(nodes,k,graph,pred,cost)
            assert obj['nominal_J']>=plans['dp']['nominal_J']-1e-10
            a,ca=pred[ix],cost[ix]
            au=[dict(audit(Y,a,r,ca,cr,price=price,frac=b,alpha=graph.alpha,
                      tau=graph.tau,seed=SEED),frac=b) for b in [.1,.25,.5,1.]]
            row=dict(dataset='knit',environment='August',actor=name,cap=cap,price=price,n=len(Y),
                errors=int((a!=Y).sum()),spend=ca.mean(),J=(a!=Y).mean()+price*ca.mean(),
                ref_errors=int((r!=Y).sum()),ref_spend=cr.mean(),ref_J=(r!=Y).mean()+price*cr.mean(),
                dp_J=(plans['dp']['pred'][ix]!=Y).mean()+price*plans['dp']['cost'][ix].mean(),
                dp_nominal=plans['dp']['nominal_J'],max_cost=cost.max(),
                first=first,nominal_J=obj['nominal_J'])
            assert abs(au[1]['gap']-(row['J']-row['ref_J']))<1e-12
            pairs[mode,name]=(pred,cost)
            if name in ('team','repair'):
                row.update(nodes=len(nodes),initial=obj['initial'],soft_J=obj['soft_J'],
                           gain=obj.get('gain',0.),root_gain=obj.get('root_gain',0.))
                tr=encode(dict(nodes=nodes,summary=row,audit=au))
                scenarios[mode][name]=tr
                if mode=='base':
                    orig=json.loads((OUT/(name+'_trace.json')).read_text())
                    assert tr['audit']==orig['audit']
                    for n,m in zip(tr['nodes'],orig['nodes'],strict=True):
                        assert n['s']==m['s'] and n['action']==m['action']
                        assert n['proposals']==m['proposals'] and n['label']==m['label']
                        assert all(
                           u==v or (u is not None and v is not None and abs(u-v)<1e-12)
                           for u,v in zip(n['scores'],m['scores'],strict=True))
            rows.append(dict(workflow=mode,policy=name,first=graph.panels[first]['id'] if first>=0 else 'stop',
                     errors=row['errors'],mean_cost=ca.mean(),loss=row['J'],fitted=row['nominal_J'],
                     **{key:au[1][key] for key in ('m','q','harm','benefit','upper_harm','lower_benefit','upper_gap','eligible')}))
    base,bc=pairs['base','repair']
    ordered,oc=pairs['ordered','repair']
    extra=oc[ix]-bc[ix]
    metrics['comparison']=dict(tuples=int(base.size),label_changes=int((base!=ordered).sum()),
            extra_panel=int((extra==.25).sum()),same_count=int((extra==0).sum()),
            delta_J=float(graph.price*extra.mean()),fitted_DP_change=rows[-1]['fitted']-rows[4]['fitted'])
    assert np.array_equal(base,ordered) and np.isin(extra,[0,.25]).all()
    for mode in ('base','ordered'):
        for q,z in zip(pairs[mode,'repair'],pairs[mode,'dp']):
            assert np.array_equal(q,z)
    assert abs(rows[7]['loss']-rows[2]['loss']-metrics['comparison']['delta_J'])<1e-10
    print(metrics)
    df=pd.DataFrame(rows)
    print(df.round(6).to_string(index=False))
    df.to_csv(OUT/'ontology_comparison.csv',index=False)
    (OUT/'ontology_checks.json').write_text(json.dumps(metrics,indent=2)+'\n')
    payload=dict(version=graph.version,panels=graph.panels,target=graph.target,cap=graph.cap,
          price=graph.price,cuts=graph.cuts,alpha=graph.alpha,tau=graph.tau,reviewer=graph.reviewer,
          scenarios={'ordered':scenarios['ordered']},checks=metrics)
    (WEB/'ontology-data.js').write_text('window.TEX_ONTOLOGY='+json.dumps(payload,ensure_ascii=True,
                 allow_nan=False,separators=(',',':'))+';\n')

if __name__=='__main__':run()
