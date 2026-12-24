"""Reproduce the 2 by 2 fixed-log comparison and a feasible reference policy.
Run from study/. Produce aggregate counts and the browser comparison.
"""
import os,sys,json
from pathlib import Path
from itertools import product
from math import comb
from fractions import Fraction
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent
import experiment as exp
from team import Team,SEED
from ontology import catalog
from policy_replay import singleton_outputs
from release_audit import audit,_upper
from power_team import probability

def lift(d, ref, graph, price):
    """Simulate original greedy using two histories, physical and visible to greedy.
    Money is charged once per acquired panel, even when requested again virtually.
    The original policy's internal budget excludes prerequisites. Check actual cap.
    """
    assert graph.cap==1 and graph.bits==(0,0,2,0)
    out=np.full_like(ref['pred'],-1)
    masks=np.zeros_like(ref['masks'])
    for row in product(range(d.k),repeat=d.n):
        s=d.root
        seen={}
        active=0
        for depth in range(d.n+1):
            # Rebuild the original greedy action using only the virtual history.
            best=0
            action=None
            for i,children in d.next[s].items():
                gain=d.stop[s]-int(price*1000)*d.c[i]*d.mass[s]-sum(d.stop[t] for t in children)
                if gain>best and gain*10**10>d.mass[s]*d.total*1000:
                    action=i
                    best=gain
            if action is None:break
            for j in [*graph.pre[action],action]:
                if j not in seen:
                    assert graph.ready(active,j) and d.spend[active]+d.c[j]<=d.total*graph.cap
                    seen[j]=row[j]
                    active|=1<<j
            s=d.next[s][action][seen[action]]
        assert action is None and graph.closed(active)
        out[row]=d.label[s]
        masks[row]=active
    expected=ref['masks']|(((ref['masks']&4)!=0).astype(int)<<1)
    assert np.array_equal(expected,masks) and np.array_equal(out,ref['pred'])
    return out, np.asarray(d.spend)[masks]/d.total, masks

def inputs():
    dataset=exp.textile(None)
    fit,val,hold=next(exp.splits('knit',dataset))
    test=hold['August']
    assert not (fit&test|fit&val|test&val).any()
    x,k=singleton_outputs(dataset,fit)
    z=tuple(x[test].T)
    y=dataset['y'][test]
    n=len(y)
    assert n==4300 and SEED==241226
    agents={}; refs={}
    for mode,suffix in [('base','0'),('ordered','1')]:
        g=catalog(mode)
        price=g.price
        E=Team(x[val],dataset['y'][val],k,dataset['cost'],g.cap,price,g)
        plans=E.d.plan(g.cap,price,g)
        r=plans['greedy']
        a,cost,_=E.compile(E.repair(E.train()))
        assert np.array_equal(a,plans['dp']['pred']) and np.array_equal(cost,plans['dp']['cost'])
        agents['A'+suffix]=(a,cost)
        refs['G'+suffix]=(r['pred'],r['cost'])
        if suffix=='0':original=r
    la,lc,lm=lift(E.d,original,g,price)
    refs['L0']=(la,lc)
    # Sensitivity: with exactly the same purchases as L0, instead expose
    # every physical message to the terminal posterior-mode classifier.
    lp=np.empty_like(la)
    for row in product(range(k),repeat=E.n):
        observed=tuple(v if lm[row]&(1<<i) else k for i,v in enumerate(row))
        lp[row]=E.d.label[observed]
    refs['P0']=(lp,lc)
    assert (agents['A0'][0]==agents['A1'][0]).all()
    assert (refs['G0'][0]==la).all() and lc.max()<=1
    assert (refs['G0'][1]<=lc).all()
    assert (original['masks']&4!=0).all()
    return dataset,x,fit,val,hold,agents,refs,g
def main():
    os.chdir(HERE)
    dataset,x,fit,val,hold,agents,refs,g=inputs()
    z=tuple(x[hold['August']].T)
    y=dataset['y'][hold['August']]
    n=len(y)
    price=g.price
    la,lc=refs['L0']
    # Full quarter audit. The original seed and disagreement index ordering
    # are kept identical whenever the comparator predictions remain the same.
    table=[];adjusted=[]
    for cand,ref,description in [('A0','G0','original'),('A1','G0','historical_only'),
              ('A0','G1','cross_check_only'),('A1','G1','ordered'),('A1','L0','ordered_replay'),('A1','P0','ordered_posterior')]:
        a,ca=[v[z] for v in agents[cand]]
        r,cr=[v[z] for v in refs[ref]]
        result=audit(y,a,r,ca,cr,price=price,frac=.25,alpha=g.alpha,tau=g.tau,seed=SEED)
        if cand=='A1' and ref in ['G1','L0','P0']:
            # Illustrative family only. No post-selection guarantee.
            r3=audit(y,a,r,ca,cr,price=price,frac=.25,alpha=1/60,tau=g.tau,seed=SEED)
            adjusted.append(dict(reference=ref,**r3))
        census=audit(y,a,r,ca,cr,price=price,frac=1,alpha=g.alpha,tau=g.tau,seed=SEED)
        assert census['upper_harm']==result['harm'] and abs(census['upper_gap']-result['gap'])<1e-14
        prob=probability(n,result['m'],result['q'],result['harm'],result['benefit'],result['cost_term'])
        table.append(dict(candidate=cand,reference=ref,scope=description,
            errors_A=int((a!=y).sum()),errors_R=int((r!=y).sum()),cost_A=ca.mean(),
            cost_R=cr.mean(),loss_A=(a!=y).mean()+price*ca.mean(),
            loss_R=(r!=y).mean()+price*cr.mean(),**result,census_eligible=census['eligible'],
            pass_probability=prob))
    simultaneous=pd.DataFrame(adjusted)
    print(simultaneous.to_string(index=False))
    simultaneous.to_csv('results/three_refs.csv',index=False)
    f=pd.DataFrame(table)
    print(f.to_string(index=False))
    f.to_csv('results/paired_audit.csv',index=False)
    assert list(f.upper_harm[:5])==[50,50,256,256,50]
    assert list(f.harm[:5])==[40,40,209,209,40]
    assert list(f.eligible[:5])==[True,True,False,False,True]
    assert np.array_equal(f.eligible,f.census_eligible)
    assert f.iloc[-1].errors_R==434 and f.iloc[-1].upper_harm==52
    a=agents['A0'][0][z]
    r0,r1=refs['G0'][0][z],refs['G1'][0][z]
    df=pd.DataFrame(dict(A_correct=(a==y),G0_correct=(r0==y),G1_correct=(r1==y)))
    cross=df.value_counts(sort=False).rename('count').reset_index().sort_values(list(df.columns))
    print(cross.to_string(index=False))
    cross.to_csv('results/overlap.csv',index=False)
    changed=(r0!=r1)
    wrong=(a!=y)
    entered=wrong&(r0!=y)&(r1==y)
    left=wrong&(r0==y)&(r1!=y)
    const=wrong&(r0==y)&(r1==y)
    none=wrong&(r0!=y)&(r1!=y)
    assert (entered.sum()-left.sum())==169
    assert int(entered.sum()+left.sum()+const.sum()+none.sum())==403
    details=dict(records=n,tuples=int(la.size),
       candidate_change=int((agents['A0'][0]!=agents['A1'][0]).sum()),
       greedy_change=int(changed.sum()),in_both=int(const.sum()),
       G0_only=int(left.sum()),G1_only=int(entered.sum()),in_neither=int(none.sum()),
       reference_union=int((wrong&((r0==y)|(r1==y))).sum()),
       extra_candidate=int((agents['A1'][1][z]>agents['A0'][1][z]).sum()),
       extra_reference=int((lc[z]>refs['G0'][1][z]).sum()),lift_max_cost=float(lc.max()))
    print(details)
    Path('results/summary.json').write_text(json.dumps(details,indent=2)+'\n')
    # Sensitivity to the plan and equal label count. No sequential stopping.
    sensitivity=[]
    for ref,amt in [('G0',55),('G1',55),('G1',269),('L0',55)]:
        row=f[(f.candidate=='A1')&(f.reference==ref)].iloc[0]
        m,h,b=int(row.m),int(row.harm),int(row.benefit)
        limit=max((v for v in range(amt+1) if _upper(m,amt,v,Fraction(1,40))<=86),default=-1)
        p_harm=sum(comb(h,j)*comb(m-h,amt-j) for j in range(limit+1))/comb(m,amt)
        p_joint=probability(n,m,amt,h,b,row.cost_term)
        assert p_joint<=p_harm
        sensitivity.append(dict(reference=ref,m=m,q=amt,max_sample_harm_for_protection=limit,
             p_protection=p_harm,p_both=p_joint))
    d=pd.DataFrame(sensitivity)
    d.to_csv('results/plans.csv',index=False)
    print(d.to_string(index=False))
    payload=dict(paired=f.to_dict('records'),simultaneous=simultaneous.to_dict('records'),
                 summary=details,overlap=cross.to_dict('records'))
    web=PROJECT/'web' if (PROJECT/'web/team.html').exists() else PROJECT
    (web/'reference-data.js').write_text('window.TEX_REFERENCE='+json.dumps(payload,separators=(',',':'),allow_nan=False)+';\n')

if __name__=='__main__':main()
