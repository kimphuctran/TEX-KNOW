"""Fixed-price, fixed-order knitting controls and exact empirical frontiers.

No data download. All fitting uses labelled June and July rows only. Outcomes
on August are used for retrospective evaluation and hindsight bounds only.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/'design.json').read_text())
LEVELS=CFG['quantization_levels']
PRIMARY=CFG['primary_seed']
ORDER=['X','P']+['Q'+str(v) for v in LEVELS]+['H']
cost,price=CFG['fixed_budget'],CFG['price']
assert cost==0.5 and price==.10 and CFG['tolerance']==.02

def read_extract(path):
    frame=pd.read_csv(path,keep_default_na=False)
    date=pd.to_datetime(frame.date)
    month=date.dt.month.to_numpy()
    idx=[np.flatnonzero(month==t) for t in (6,7,8)]
    assert [len(m) for m in idx]==[4401,3868,4300]
    assert len(frame)==sum(map(len,idx))
    june,july,aug=idx
    assert date.iloc[june].max()<date.iloc[july].min()<date.iloc[aug].min()
    assert date.iloc[july].max()<date.iloc[aug].min()
    y=np.digitize(frame.GSM,[140.,200.],right=True)
    assert np.isfinite(frame.GSM).all() and set(np.unique(y))=={0,1,2}
    enc=[]
    for cols in [['construction'],['yarn','composition']]:
        f=OneHotEncoder(handle_unknown='ignore',sparse_output=False,dtype=np.float32)
        f.fit(frame.iloc[june][cols])
        enc.append(f.transform(frame[cols]))
    groups={'August':np.arange(len(aug)), 'August_new':np.flatnonzero(frame.novel.to_numpy()[aug]==1)}
    assert len(groups['August_new'])==1168
    for week in range(4):
        groups[f'week_{week+1}']=np.flatnonzero((date.iloc[aug].dt.day.to_numpy()-1)//7==week)
    assert sum(len(groups[f'week_{i}']) for i in range(1,5))==4300
    fields=frame[['construction','yarn','composition']]
    # The identifier below is used only for counting duplicate strings.
    strings=pd.factorize(pd.MultiIndex.from_frame(fields),sort=False)[0][:,None]
    return enc,y,idx,groups,strings

def forest(seed,max_features):
    return ExtraTreesClassifier(n_estimators=96,min_samples_leaf=2,max_features=max_features,
                                random_state=seed,n_jobs=1)

def winner(p):
    return p.argmax(axis=1)

def quantize(p,L):
    assert L>0 and (L & (L-1))==0
    return np.minimum(L-1,np.floor(p[:,:2]*L).astype(int))

def channels(prob):
    # Width fixed at six features per panel, including redundant winner.
    # P_plain ablates the redundant winner bit field on the same probabilities.
    def one(j):
        a,b=prob[j],np.eye(3)[winner(prob[j])]
        arms={'P':np.c_[b,a], 'H':np.c_[b,np.zeros_like(a)],'P_plain':a}
        old=None
        for L in LEVELS:
            raw=quantize(a,L)
            if old is not None:assert np.array_equal(old//2,raw)
            old=raw
            v=raw/L
            arms['Q'+str(L)]=np.c_[b,v,1-v.sum(1)]
        return arms
    u,v=one(0),one(1)
    return {k:np.column_stack([u[k],v[k]]) for k in u}

def codes(Z):
    return np.unique(Z,axis=0,return_inverse=True)[1].reshape(-1)

def nested(fine,coarse):
    i=np.argsort(fine)
    return not np.any((np.diff(fine[i])==0)&(np.diff(coarse[i])!=0))

def tabulate(z,y,n=None):
    if n is None:n=int(z.max())+1
    return np.bincount(3*z+y,minlength=3*n).reshape(n,3)

def lookup(ztrain,ytrain,ztest):
    # Computing a dictionary on the labelled training fold only gives no
    # access to the composition or labels of the test fold.
    keys=codes(ztrain)
    labels=tabulate(keys,ytrain).argmax(1)
    d=dict(zip(map(tuple,ztrain),labels[keys]))
    known=np.fromiter((tuple(x) in d for x in ztest),bool,len(ztest))
    pred=np.fromiter((d.get(tuple(x),0) for x in ztest),int,len(ztest))
    return pred,known

def fit(enc,train,plan,evaluate,y_june,y_july,seed,all_families=True):
    # No August outcomes are passed to this function.
    X=np.column_stack(enc)
    raw=forest(seed+6,'sqrt').fit(X[train],y_june).predict(X[evaluate])
    jt=np.r_[plan,evaluate]
    prob=[forest(seed+mask,'sqrt').fit(a[train],y_june).predict_proba(a[jt])
          for mask,a in zip((2,4),enc)]
    for p in prob:
        assert np.allclose(p.sum(1),1) and np.all(p>=0)
    z=channels(prob)
    z['X']=X[jt]
    z['X_plus_P']=np.c_[z['X'],z['P']]
    m=len(plan)
    ans={('historical','X'):raw}
    known={}
    for name in ORDER+['P_plain','X_plus_P']:
        first,second=z[name][:m],z[name][m:]
        pred,known[name]=lookup(first,y_july,second)
        ans['cell',name]=pred
        for family in CFG['decoders'][1:]:
            if not all_families and family!='ET': continue
            if family=='logit':
                clf=LogisticRegression(solver='lbfgs',C=1.,max_iter=3000,tol=1.e-8)
            else:
                clf=forest(seed+6,1.0 if family=='ET' else 'sqrt')
            clf.fit(first,y_july)
            if family=='logit':assert clf.n_iter_.max()<clf.max_iter
            ans[family,name]=clf.predict(second)
    return ans,{k:v[m:] for k,v in z.items()},known,prob

def paired(a,b,y):
    # a is candidate, b is reference. Both are evaluated on identical rows.
    x=int(((a!=y)&(b==y)).sum()); g=int(((a==y)&(b!=y)).sum())
    n=int((a!=b).sum()); delta=x-g
    assert int((a!=y).sum()-(b!=y).sum())==delta
    return dict(n=len(y),disagreements=n,h=x,corrections=g,joint_errors_on_disagreements=n-x-g,
                delta_errors=delta,delta_J=delta/len(y))

def frontier(c,r):
    """Minimum errors indexed by exact lost-correct count, using integers."""
    N=int(c.sum()); inf=N+1
    best=np.array([0],dtype=int)
    for freq,prot in zip(c,r):
        e=freq.sum()-freq; h=prot.sum()-prot
        nxt=np.full(len(best)+int(h.max()),inf,dtype=int)
        for k in range(3):
            part=nxt[h[k]:h[k]+len(best)]
            np.minimum(part,best+e[k],out=part)
        best=nxt
    idx=np.flatnonzero(np.diff(np.r_[inf,np.minimum.accumulate(best)])<0)
    assert idx[0]==int((r.sum(1)-r.max(1)).sum())
    assert best[idx[-1]]==int(N-c.max(1).sum())
    return idx,best[idx]

def bounds(Z,y,raw):
    code=codes(Z)
    C=tabulate(code,y)
    R=tabulate(code[raw==y],y[raw==y],len(C))
    k,e=frontier(C,R)
    budget=len(y)//50
    j=np.flatnonzero(k<=budget)
    feasible=np.flatnonzero(e<(raw!=y).sum())
    return dict(n=len(y),cells=len(C),singletons=int(np.sum(C.sum(1)==1)),oracle_errors=e[-1],
                min_h=k[0],h_at_min_errors=k[-1],cap_h=budget,
                constrained_errors=int(e[j[-1]]) if len(j) else None,
                h_at_constrained=int(k[j[-1]]) if len(j) else None,
                min_h_improve=int(k[feasible[0]]) if len(feasible) else None),list(zip(k,e)),C,R

def run(study,out):
    out.mkdir(exist_ok=True,parents=True)
    enc,y,(train,plan,test),groups,strings=read_extract(study/'data/knit.csv.gz')
    y0=y[test]
    pdiff=[]; metrics=[]; diagnostics=[]; pareto=[]; hard=[]; variants=[]; boundaries=[]
    drift=[]
    for seed in CFG['sensitivity_seeds']:
        print('Frozen run',seed,flush=True)
        a,z,known,prob=fit(enc,train,plan,test,y[train],y[plan],seed,seed==PRIMARY)
        raw=a['historical','X']
        hard_hat=a['cell','H']
        z['strings']=strings[test]
        chain=['strings']+ORDER
        ids={k:codes(z[k]) for k in z}
        for f,g in zip(chain,chain[1:]):assert nested(ids[f],ids[g])
        for f,g in [('P','P_plain'),('X','X_plus_P')]:
            assert nested(ids[f],ids[g]) and nested(ids[g],ids[f])
        for (f,n),pr in a.items():assert nested(ids[n],pr)
        if seed==PRIMARY:
            assert ((raw!=y0).sum(),(hard_hat!=y0).sum())==(376,494)
            assert paired(hard_hat,raw,y0)['h']==160
            assert np.array_equal(a['cell','P'],a['cell','P_plain'])
            assert np.array_equal(a['cell','X'],a['cell','X_plus_P'])
            for j,p in enumerate(prob):
                for L in LEVELS:
                    q=p[len(plan):,:2]*L
                    boundaries.append(dict(panel=['C','Y'][j],level=L,
                        argmax_ties=int(((p[len(plan):]==p[len(plan):].max(1,keepdims=True)).sum(1)>1).sum()),
                        coordinates_on_internal_edge=int(((q>0)&(q<L)&(q==np.floor(q))).sum()),
                        changed_bins_at_float32=int((quantize(p[len(plan):],L)!=quantize(p[len(plan):].astype('f'),L)).any(1).sum())))
        for cohort,sel in groups.items():
            yy=y0[sel]; rr=raw[sel]
            for (method,chan),res in a.items():
                m=res[sel]
                err=int((m!=yy).sum())
                variants.append(dict(seed=seed,cohort=cohort,decoder=method,channel=chan,
                                     errors=err,**paired(m,rr,yy)))
                if seed!=PRIMARY: continue
                prev=known[chan][sel]
                metrics.append(dict(cohort=cohort,decoder=method,channel=chan,errors=err,
                    J=err/len(yy)+price*cost,mean_credits=cost,path_cap=cost,requests=2*len(yy),
                    handoffs=len(yy),seen_july_n=int(prev.sum()),seen_july_errors=int((m[prev]!=yy[prev]).sum()),
                    unobserved_july_n=int((~prev).sum()),unobserved_july_errors=int((m[~prev]!=yy[~prev]).sum()),
                    **paired(m,rr,yy)))
            if seed!=PRIMARY:continue
            for method in CFG['decoders']:
                for cand,ref in [(g,f) for f,g in zip(ORDER,ORDER[1:])]+[(g,'X') for g in ORDER[2:]]+[('P_plain','P'),('X_plus_P','X'),('P','X_plus_P'),('H','P')]:
                    pdiff.append(dict(cohort=cohort,decoder=method,candidate=cand,reference=ref,
                              **paired(a[method,cand][sel],a[method,ref][sel],yy)))
            drift.append(dict(cohort=cohort,n=len(yy),
                   joint_strings_seen_before=int(np.isin(strings[test[sel],0],strings[np.r_[train,plan],0]).sum()),
                   any_unseen_june_field=int((z['X'][sel].sum(1)<3).sum())))
            last=np.zeros(len(yy)+1)
            for name in chain:
                b,points,C,R=bounds(z[name][sel],yy,rr)
                hist=np.full(len(yy)+1,len(yy)+1,dtype=int)
                for k,v in points:
                    hist[k:]=v
                    pareto.append(dict(cohort=cohort,channel=name,h=k,errors=v))
                assert np.all(hist>=last)
                last=hist
                diagnostics.append(dict(cohort=cohort,channel=name,**b))
                if name=='H':
                    # Report each pair in lexicographic winner order.
                    Z=z[name][sel]
                    for wh in range(9):
                        ix=(Z[:,:3].argmax(1)*3+Z[:,6:9].argmax(1))==wh
                        if not ix.any():continue
                        c=np.bincount(yy[ix],minlength=3); r=np.bincount(yy[ix&(rr==yy)],minlength=3)
                        hard.append(dict(cohort=cohort,C=wh//3,Y=wh%3,n=int(ix.sum()),y0=c[0],y1=c[1],y2=c[2],
                                  protected0=r[0],protected1=r[1],protected2=r[2],
                                  july_label=hard_hat[sel][ix][0],error_floor=c.sum()-c.max(),harm_floor=r.sum()-r.max()))
    frames={'fitted':metrics,'within_decoder':pdiff,'floors':diagnostics,'pareto':pareto,'hard_cells':hard,
            'seed_runs':variants,'feature_overlap':drift,'edges':boundaries}
    for key,rows in frames.items():
        df=pd.DataFrame(rows)
        if key=='floors':
            for n in ('constrained_errors','h_at_constrained','min_h_improve'):df[n]=df[n].astype('Int64')
        df.to_csv(out/(key+'.csv'),index=False,float_format='%.12g')
    df=pd.DataFrame(variants)
    df=df[df.decoder.isin(['cell','ET','historical'])]
    g=df.groupby(['cohort','decoder','channel']).errors.agg(['min','median','max','count'])
    assert (g['count']==len(CFG['sensitivity_seeds'])).all()
    g.to_csv(out/'seed_ranges.csv')
    print(pd.DataFrame(metrics).query("cohort=='August'").pivot(index='channel',columns='decoder',values='errors'))
    print(pd.DataFrame(diagnostics).query("cohort=='August'").to_string(index=False))

if __name__=='__main__':
    with threadpool_limits(limits=1):
        run(ROOT.parent,ROOT/'results')
