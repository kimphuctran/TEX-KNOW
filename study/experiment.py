"""Frozen panels, validation-only choices and out-of-environment evaluation.
Run from the study directory. Outputs do not require individual labels outside this script.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.preprocessing import OneHotEncoder
import hashlib, sys, os, itertools
from joblib import Parallel, delayed

OUT=Path('results')
OUT.mkdir(exist_ok=True)
PRICES=[0.,.025,.05,.10,.20]
CAPS=[.5,1.]
THRESH=[.5,.6,.7,.8,.85,.9,.95,.975,.99,1.]
SEED=241226

def panels(X,y,group,cost,train,val,test,seed=SEED,leaf=2):
    k=int(max(y[train]))+1
    assert np.all(y[train]>=0) and np.array_equal(np.unique(y[train]),np.arange(k))
    assert not (train&val|train&test|val&test).any()
    n=len(cost)
    c=np.array([sum(cost[j] for j in range(n) if (s>>j)&1) for s in range(2**n)],float)
    c/=c[-1]
    ids=np.flatnonzero(val|test)
    def fit(s):
        if not s:
            return np.broadcast_to(np.bincount(y[train],minlength=k)/train.sum(),(len(ids),k))
        cols=((s>>group)&1)>0
        clf=ExtraTreesClassifier(n_estimators=96,min_samples_leaf=leaf,max_features='sqrt',
              random_state=seed+s,n_jobs=1)
        clf.fit(X[train][:,cols],y[train])
        return clf.predict_proba(X[ids][:,cols])
    probs=np.stack(Parallel(n_jobs=int(os.getenv("WORKERS","4")),prefer='threads')(
        delayed(fit)(s) for s in range(2**n)))
    return ids,c,probs

def textile(root):
    from ontology import catalog
    graph = catalog()
    a=pd.read_csv(Path(__file__).parent/'data/knit.csv.gz',keep_default_na=False)
    dates=pd.to_datetime(a.date)
    month=dates.dt.month.to_numpy()
    novel=a.novel.to_numpy()==1
    reject=a.rejection.to_numpy()
    gsm=np.digitize(a[graph.target].to_numpy(),graph.cuts,right=True)
    stats=[]
    for key,sel in [('all',month>0),('June',month==6),('July',month==7),('August',month==8),('August_new',novel)]:
        stats.append(dict(split=key,rows=sum(sel),days=dates[sel].nunique(),numeric=sum(reject[sel]!=-1),
          positive=sum(reject[sel]==1),unknown=sum(reject[sel]==-1),missing=a.absent[sel].sum(),
          min_date=str(dates[sel].min().date()),max_date=str(dates[sel].max().date())))
    pd.DataFrame(stats).to_csv(OUT/'textile_counts.csv',index=False)
    assert novel.sum()==1168
    bags=graph.fields
    xx=[]; groups=[]
    for j,cats in enumerate(bags):
        enc=OneHotEncoder(handle_unknown='ignore',sparse_output=False,dtype=np.float32).fit(a.loc[month==6,cats])
        z=enc.transform(a[cats])
        groups.extend([j]*z.shape[1]); xx.append(z)
    X=np.column_stack(xx)
    assert np.isfinite(X).all()
    return dict(x=X,group=np.array(groups),block=month,cost=np.array(graph.cost),y=gsm,
                novel=novel,reject=reject,days=dates.dt.day.to_numpy())

def splits(tag,D):
    block=D['block']
    if tag=='hyd':
        for tr,va,te in [(3,20,100),(20,100,3),(100,3,20)]:
            yield block==tr,block==va,{str(te):block==te}
    elif tag=='gas':
        yield block<=6,block==7,{str(i):block==i for i in [8,9,10]}
    else:
        yield block==6,block==7,{'August':block==8,'August_new':D['novel']}

def gate_stats(y,early,a,b,c,price):
    """Class-conditional Frechet bounds, for fixed discrete gate outputs and fallback errors."""
    ca=c[a]; cb=c[b]; union=c[a|b]
    use,pred,ref=early
    wrong_a=(pred!=y)&use; wrong_b=ref!=y
    sp=np.where(use,ca,union)
    err=np.where(use,pred,ref)!=y
    gap=float(np.mean(err)-np.mean(wrong_b)+price*(np.mean(sp)-cb))
    stopped=np.bincount(y[use],minlength=1+y.max())
    errB=np.bincount(y[wrong_b],minlength=1+y.max())
    forced=np.maximum(0,stopped+errB-np.bincount(y)).sum()
    possible=np.minimum(stopped,errB).sum()
    x=wrong_a.mean()+price*(sp.mean()-cb)
    lo,up=x-possible/len(y),x-forced/len(y)
    assert lo-1e-10<=gap<=up+1e-10
    return dict(err=err.mean(),spend=sp.mean(),J=err.mean()+price*sp.mean(),gap=gap,
                lo=lo,up=up,stop=use.mean(),max_spend=sp.max(),errors=int(err.sum()),
                harmed=int((use&(pred!=y)&(ref==y)).sum()),helped=int((use&(pred==y)&(ref!=y)).sum()),
                switch=int((use&(pred!=ref)).sum()))

def run_data(tag,D):
    y=D['y']; rows=[]; fixed=[]; traces=[]
    for tr,v,tests in splits(tag,D):
        test=np.logical_or.reduce(list(tests.values()))
        ids,c,probs=panels(D['x'],y,D['group'],D['cost'],tr,v,test)
        P=probs.argmax(2); conf=probs.max(2); Y=y[ids]; V=v[ids]
        masks={k:m[ids] for k,m in tests.items()}
        val_err=(P[:,V]!=Y[V]).mean(1)
        for k,M in masks.items():
            for j in range(len(c)):
                fixed.append(dict(dataset=tag,environment=k,panel=j,train=tr.sum(),validation=v.sum(),test=M.sum(),
                   spend=c[j],val_err=val_err[j],err=(P[j,M]!=Y[M]).mean(),errors=(P[j,M]!=Y[M]).sum()))
        for cap,price in itertools.product(CAPS,PRICES):
            feasible=np.flatnonzero(c<=cap+1e-10)
            b=min(feasible,key=lambda j:(val_err[j]+price*c[j],c[j],j))
            def evaluate(a,t,M):
                return gate_stats(Y[M],(conf[a,M]>=t,P[a,M],P[b,M]),a,b,c,price)
            # b with a never-opened stop gate yields exact equality to itself.
            candidates=[(b,1.1,evaluate(b,1.1,V))]
            for a in feasible:
                if a==0 or c[a]>=c[b] or c[a|b]>cap+1e-10: continue
                for t in THRESH:
                    candidates.append((a,t,evaluate(a,t,V)))
            for method,key in [('fixed',None),('empirical','gap'),('robust','up')]:
                a,t,va=candidates[0] if not key else min(candidates,key=lambda x:round(x[2][key],12))
                for k,M in masks.items():
                    r=evaluate(a,t,M)
                    assert max(c[a],c[a|b],r['max_spend'])<=cap+1e-9
                    rows.append(dict(dataset=tag,environment=k,n=M.sum(),cap=cap,price=price,method=method,
                             screen=a,ref=b,threshold=t,val_gap=va['gap'],val_up=va['up'],val_J=va['J'],
                             ref_error=(P[b,M]!=Y[M]).mean(),ref_spend=c[b],**r))
                    if price==.10 and cap==1 and k!='August_new':
                        stop=conf[a,M]>=t
                        for idx,h,pa,pb,s in zip(ids[M],Y[M],P[a,M],P[b,M],stop):
                            traces.append([tag,k,idx,method,h,pa if s else pb,pb,c[a] if s else c[a|b],c[b],int(s)])
    pd.DataFrame(rows).to_csv(OUT/(tag+'_gates.csv'),index=False)
    pd.DataFrame(fixed).to_csv(OUT/(tag+'_fixed.csv'),index=False)
    pd.DataFrame(traces,columns='dataset environment row_index policy label prediction reference spend ref_spend stopped'.split()).to_csv(OUT/(tag+'_traces.csv.gz'),index=False)
    r=pd.DataFrame(rows)
    print(r.query('cap==1 & price==.1')[['dataset','environment','n','method','screen','ref','threshold','val_gap','val_up','err','spend','gap','up']].round(5).to_string(index=False),flush=True)

if __name__=='__main__':
    root=Path(sys.argv[1] if len(sys.argv)>1 else 'input')
    for tag in (sys.argv[2:] or ['knit','hyd','gas']):
        D=textile(root) if tag=='knit' else np.load(root/(tag+'.npz'))
        run_data(tag,D)
