"""Sharp finite-log missing-label analysis. Missing labels are never filled for fitting."""
from experiment import panels,textile,OUT
from pathlib import Path
import numpy as np
import pandas as pd

def analyse(reject,early,pred,ref,cA,cR,weight,price):
    known=reject!=-1
    pol=np.where(early,pred,ref)
    spend=np.where(early,cA,cR)
    dc=price*(spend-cR)
    d0=pol.astype(float)-ref.astype(float)
    d1=-weight*d0
    posted=np.where(reject==0,d0,d1)
    upper=np.where(known,posted,np.maximum(d0,d1))+dc
    lower=np.where(known,posted,np.minimum(d0,d1))+dc
    observed=(posted+dc)[known].mean()
    flip=(~known)&(pol!=ref)
    assert np.isclose((upper-lower).sum(),flip.sum()*(weight+1))
    return dict(n=len(pol),valid=known.sum(),positive=sum(reject==1),unknown=sum(~known),
                changed_unknown=flip.sum(),extra_reviews=sum(flip&(pol==1)),lost_reviews=sum(flip&(pol==0)),
                observed=observed,lower=lower.mean(),upper=upper.mean(),spend=spend.mean(),early=early.mean(),
                known_FN=sum((reject==1)&(pol==0)),known_FP=sum((reject==0)&(pol==1)),
                ref_FN=sum((reject==1)&(ref==0)),ref_FP=sum((reject==0)&(ref==1)))

def main():
    D=textile(Path('input')); y=D['reject']; mo=D['block']
    ids,c,p=panels(D['x'],y,D['group'],D['cost'],(mo==6)&(y>=0),mo==7,mo==8,leaf=10)
    r=p[:,:,1]; Y=y[ids]; V=mo[ids]==7
    masks={'July':V,'August':mo[ids]==8,'August_new':D['novel'][ids]}
    out=[]; witnesses=[]
    for w in [5,10,20,40]:
        pred=r>=1/(1+w)
        risk=np.minimum(w*r,1-r)
        for price in [.025,.05,.1,.2]:
            def evaluate(a,t,M):
                return analyse(Y[M],risk[a,M]<=t,pred[a,M],pred[-1,M],c[a],1.,w,price)
            candidates=[(15,-1,evaluate(15,-1,V))]
            for j in range(1,15):
                for t in [.025,.05,.1,.15,.2,.3,.4,.5,.6,.7,.8,.9,1.]:
                    candidates.append((j,t,evaluate(j,t,V)))
            for key in ['observed','upper']:
                a,t,_=min(candidates,key=lambda x:round(x[2][key],12))
                for k,M in masks.items():
                    res=evaluate(a,t,M)
                    out.append(dict(weight=w,price=price,select=key,environment=k,panel=a,threshold=t,**res))
                    if w==20 and price==.1 and k=='August':
                        for ix in np.flatnonzero(M&(Y==-1)&(risk[a]<=t)&(pred[a]!=pred[-1])):
                            witnesses.append(dict(select=key,source_excel_row=int(ids[ix]+2),candidate=int(pred[a,ix]),
                                reference=int(pred[-1,ix]),interval_width_reduction=(1+w)/sum(M)))
    df=pd.DataFrame(out); df.to_csv(OUT/'missing.csv',index=False)
    pd.DataFrame(witnesses,columns=['select','source_excel_row','candidate','reference','interval_width_reduction']).to_csv(OUT/'review_rows.csv',index=False)
    print(df.query('price==.10 and weight==20').round(5).to_string(index=False))
if __name__=='__main__': main()
