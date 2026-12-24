"""Protection against several frozen incumbents under a hard path cap.

The flow variables are realization weights conditional on compatible full
outcomes. Every outgoing test edge feeds ALL possible messages. This makes
the constraints independent of the evaluation law. Only the objective and
the protection vectors change with the law. Full-cap certificates below
also use a separate direct optimization over complete message tuples.
"""
from pathlib import Path
from itertools import product
from fractions import Fraction as F
import json
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, hstack
from counterfactual import inputs
from release_audit import audit
OUT=Path(__file__).resolve().parent/'results'
NAMES=['G1','L0','P0']
PRICE=.1

def masses(x,y,mask,smooth=False):
    a=np.zeros((81,3),dtype=np.int64)
    np.add.at(a,(np.ravel_multi_index(tuple(x[mask].T),(3,)*4),y[mask]),1)
    if smooth: a=99*243*a+int(mask.sum())
    return a

def transfer(a,refs):
    # Coefficient for predicting k on atom x, weighted by atom mass.
    truth=a[None,:,:]*(refs[:,:,None]==np.arange(a.shape[1]))
    return truth.sum(2,keepdims=True)-truth

def full_floor(a,refs,integer=False):
    """Primal with one distribution over labels per complete tuple."""
    m,n=refs.shape
    k=a.shape[1]
    h=transfer(a,refs)
    H=h.reshape(m,-1)/a.sum()
    z=linprog(np.r_[np.zeros(k*n),1],A_ub=np.c_[H,-np.ones(m)],b_ub=np.zeros(m),
              A_eq=np.c_[np.kron(np.eye(n),np.ones((1,k))),np.zeros(n)],b_eq=np.ones(n),
              integrality=np.r_[np.ones(n*k),0] if integer else None,
              options={'mip_rel_gap':0.} if integer else {'dual_feasibility_tolerance':1e-10,
                                                           'primal_feasibility_tolerance':1e-10})
    assert z.success,z.message
    if integer:
        assert np.max(abs(z.x[:-1]-np.rint(z.x[:-1])))<1e-6
        return float(np.max(H@np.rint(z.x[:-1])))
    w=-z.ineqlin.marginals
    dual=(w@H).reshape(n,k).min(1).sum()
    assert abs(z.fun-dual)<1e-9 and abs(w.sum()-1)<1e-10
    return z.fun,w,z.x[:-1].reshape(n,k)

def rational_certificate(a,refs):
    """Certify a numeric primal and dual by exact rational substitution."""
    v,w,q=full_floor(a,refs)
    h=transfer(a,refs)
    m,n,k=h.shape
    # Resolve the numerical basis (at most m pivots) over rationals.
    def solve_linear(rows):
        table=[[F(int(t)) for t in row] for row in rows]
        for j in range(len(table)):
            pivot=next(i for i in range(j,len(table)) if table[i][j])
            table[j],table[pivot]=table[pivot],table[j]
            table[j]=[t/table[j][j] for t in table[j]]
            for i in range(len(table)):
                if i!=j:
                    table[i]=[t-table[i][j]*u for t,u in zip(table[i],table[j])]
        return [r[-1] for r in table]
    active=np.flatnonzero(w>1e-8)
    base=q.argmax(1)
    moves=[(i,b) for i in range(n) for b in range(k) if b!=base[i] and q[i,b]>1e-8]
    if len(active)!=len(moves)+1:
        # Degenerate bases can have more binding references than mixing atoms.
        # For small empirical integer counts try short fractions. Exact
        # substitution below, rather than proximity, decides acceptance.
        weights=[F(float(b)).limit_denominator(100000) for b in w]
        policy=[[F(float(r)).limit_denominator(100000) for r in row] for row in q]
    else:
        diff=np.array([h[:,i,b]-h[:,i,base[i]] for i,b in moves]).reshape(len(moves),m)
        start=h[:,np.arange(n),base].sum(1)
        weights=[F(0)]*m
        dual_system=[list(d[active])+[0] for d in diff]+[[1]*len(active)+[1]]
        for j,u in zip(active,solve_linear(dual_system)):weights[j]=u
        qs=solve_linear([list(diff[:,j])+[-1,-start[j]] for j in active])
        policy=[[F(int(b==base[i])) for b in range(k)] for i in range(n)]
        for (i,b),u in zip(moves,qs):
            policy[i][b]=u
            policy[i][base[i]]-=u
    assert sum(weights)==1 and min(weights)>=0
    assert all(sum(row)==1 and min(row)>=0 for row in policy)
    loss=[sum(int(h[j,i,b])*policy[i][b] for i in range(n) for b in range(k)) for j in range(m)]
    dual=sum(min(sum(weights[j]*int(h[j,i,b]) for j in range(m)) for b in range(k)) for i in range(n))
    assert max(loss)==dual
    value=dual/int(a.sum())
    assert abs(float(value)-v)<1e-9
    return dict(rate=str(value),weights=list(map(str,weights)),primal=[list(map(str,row)) for row in policy],
                harm=[str(b/int(a.sum())) for b in loss],mixing_atoms=sum(max(row)<1 for row in policy))

def det_counts(a,refs):
    """Exact Pareto recursion over integer harm counts for 3 incumbents."""
    assert len(refs)==3
    frontier={(0,0,0)}
    for costs in sorted(transfer(a,refs).transpose(1,2,0),key=lambda c:-int(c.max())):
        if (costs.sum(1)==0).any():continue
        cand={(u+int(p),v+int(q),w+int(r)) for u,v,w in frontier for p,q,r in costs}
        # In increasing first coordinate, keep only undominated second/third.
        frontier=set();best={}
        for u,v,w in sorted(cand):
            if any(j<=v and l<=w for j,l in best.items()):continue
            best[v]=w
            frontier.add((u,v,w))
    return min(map(max,frontier))

class Flow:
    def __init__(self,a,refs,g,cap):
        self.a=a
        self.refs=refs
        self.g=g
        self.cap=cap
        prob=a/a.sum()
        self.prob=prob
        self.tuples=np.array(list(product(range(3),repeat=4)))
        states=[]
        for s in product(range(-1,3),repeat=4):
            mask=sum(1<<j for j,z in enumerate(s) if z!=-1)
            if g.closed(mask) and mask.bit_count()*.25<=cap:states.append((s,mask))
        self.ids={s:i for i,(s,_) in enumerate(states)}
        self.s=states
        self.edges=[]
        self.by_state=[]
        col=[];row=[];val=[]
        J=[];H=[]
        harm=transfer(prob,refs)
        for i,(s,mask) in enumerate(states):
            matches=((self.tuples==s)|(np.array(s)==-1)).all(1)
            lbl=prob[matches].sum(0)
            total=lbl.sum()
            self.by_state.append([])
            def action(code,fee,risks,targets):
                j=len(self.edges)
                self.by_state[i].append(j)
                self.edges.append((i,code,targets))
                for u,v in [(i,1)]+[(t,-1) for t in targets]:
                    col.append(j);row.append(u);val.append(v)
                J.append(fee);H.append(risks)
            loss=harm[:,matches,:].sum(1)
            for k in range(3):action(-k-1,total-lbl[k],loss[:,k],[])
            if (mask.bit_count()+1)*.25<=cap:
                for j in range(4):
                    if g.ready(mask,j):
                        children=[self.ids[s[:j]+(v,)+s[j+1:]] for v in range(3)]
                        action(j,total*PRICE*.25,np.zeros(len(refs)),children)
        self.mat=coo_matrix((val,(row,col)),shape=(len(states),len(J))).tocsr()
        self.rhs=np.zeros(len(states));self.rhs[0]=1
        self.J=np.array(J);self.H=np.array(H).T

    def solve(self,tau=None,pure=False):
        # Scale the rates to counts to keep small nonzero masses significant.
        scale=4300.
        m=len(self.refs)
        A=self.mat
        h=self.H*scale
        if tau is None:
            c=np.r_[np.zeros(len(self.J)),1.]
            A=hstack((A,coo_matrix((len(self.s),1))))
            h=np.c_[h,-np.ones(m)]
            rhs=np.zeros(m)
        else:
            c=self.J*scale
            rhs=np.full(m,tau*scale)
        binary=np.ones(len(c)) if pure else None
        if pure and tau is None:binary[-1]=0
        z=linprog(c,A_ub=h,b_ub=rhs,A_eq=A,b_eq=self.rhs,
               bounds=(0,None),integrality=binary,
               options={'mip_rel_gap':0.} if pure else {'dual_feasibility_tolerance':1e-10,
                                                      'primal_feasibility_tolerance':1e-10})
        if z.status==2:return None
        assert z.success,z.message
        q=z.x[:len(self.J)]
        if pure:
            assert max(abs(q-q.round()))<1e-6
            q=q.round()
        assert np.max(abs(self.mat@q-self.rhs))<1e-7
        assert q.max()<=1+1e-7 and q.min()>=-1e-7
        harm=self.H@q
        assert max(harm)<=(z.fun/scale if tau is None else tau)+1e-8
        if not pure:
            w=-z.ineqlin.marginals
            prices=(np.zeros_like(self.J) if tau is None else self.J)+w@self.H
            if tau is None:assert abs(w.sum()-1)<1e-8
            v=np.zeros(len(self.s))
            for i in sorted(range(len(v)),key=lambda i:-self.s[i][1].bit_count()):
                v[i]=min(prices[j]+sum(v[t] for t in self.edges[j][2]) for j in self.by_state[i])
            assert abs(v[0]-(0 if tau is None else tau*w.sum())-z.fun/scale)<1e-8
        return dict(value=z.fun/scale,realization=q,harm=harm)

    def decode(self,q):
        # Outcome-conditional distributions over eventual label and panel count.
        res=np.zeros((81,3,5))
        rules=[]
        for row,js in enumerate(self.by_state):
            total=q[js].sum()
            if total<1e-13:continue
            s,mask=self.s[row]
            matches=((self.tuples==s)|(np.array(s)==-1)).all(1)
            decisions=[]
            for j in js:
                if q[j]<=1e-13:continue
                _,code,children=self.edges[j]
                decisions.append([int(code),float(q[j]/total)])
                if code<0:res[matches,-code-1,mask.bit_count()]+=q[j]
            rules.append([list(s),decisions])
        assert np.allclose(res.sum((1,2)),1,atol=1e-9)
        assert np.where(res>1.e-10)[2].max()*.25<=self.cap
        return res,rules

def evaluate(P,res,refs,rc):
    p=P/P.sum()
    pred=res.sum(2)
    cost=(res@(np.arange(5)*.25)).sum(1)
    err=1-(p*pred).sum()
    spend=p.sum(1)@cost
    h=(transfer(p,refs)*pred[None]).sum((1,2))
    ref_j=1-np.array([p[np.arange(81),r].sum() for r in refs])+PRICE*(rc@p.sum(1))
    row=dict(error=err,spend=spend,J=err+PRICE*spend,best_reference_J=min(ref_j),
         max_gap=err+PRICE*spend-min(ref_j),worst_harm=max(h),**dict(zip(NAMES,h)))
    return row

def main():
    D,x,fit,val,hold,agents,ref,g=inputs()
    assert len(g.cost)==4 and len(set(g.cost))==1 and g.price==PRICE and g.cap==1
    assert g.bits==(0,0,2,0) and x.shape[1]==4
    refs=np.array([ref[j][0].ravel() for j in NAMES])
    rc=np.array([ref[j][1].ravel() for j in NAMES])
    law={'plan':masses(x,D['y'],val,True),'July':masses(x,D['y'],val),
         'August':masses(x,D['y'],hold['August']),'new_lots':masses(x,D['y'],hold['August_new'])}
    # Aggregates only. Rows index the 81 message tuples in lexicographic
    # order, with no production identifiers, dates or individual traces.
    aggregates=dict(order=NAMES,labels=refs.tolist(),spend=rc.tolist(),
                    counts={tag:a.tolist() for tag,a in law.items() if tag!='plan'})
    (OUT/'frontier_inputs.json').write_text(json.dumps(aggregates,separators=(',',':'))+'\n')
    floors=[];policies={};results=[];cert={};optima=[];tests=[]
    for tag,a in law.items():
        cert[tag]=rational_certificate(a,refs)
        v=float(F(cert[tag]['rate']))
        dp=full_floor(a,refs,True)
        exact=det_counts(a,refs)
        assert abs(exact/a.sum()-dp)<1e-9
        cert[tag]['pure_numerator']=int(exact)
        cert[tag]['denominator']=int(a.sum())
        if tag=='plan':exact=None
        print(tag,cert[tag]['rate'],cert[tag]['weights'],dp,flush=True)
        for cap in [.25,.5,.75,1.]:
            flow=Flow(a,refs,g,cap)
            phi=flow.solve()['value']
            if cap==1:assert abs(phi-v)<1e-9
            floors.append(dict(law=tag,cap=cap,states=len(flow.s),actions=len(flow.J),
                minimum_worst_harm=phi,full_pure_floor=dp,full_pure_count=exact))
            if cap!=1:continue
            for tau in [.02,.025,.03,.05]:
                for kind in ['mixed','pure']:
                    sol=flow.solve(tau,pure=kind=='pure')
                    if sol is None:
                        assert (v if kind=='mixed' else dp)>tau-1e-8
                        optima.append(dict(law=tag,kind=kind,tau=tau,feasible=False))
                        continue
                    res,rules=flow.decode(sol['realization'])
                    perf=evaluate(a,res,refs,rc)
                    assert abs(perf['J']-sol['value'])<1e-8
                    assert np.max(abs(np.array([perf[n] for n in NAMES])-sol['harm']))<1e-8
                    optima.append(dict(law=tag,kind=kind,tau=tau,feasible=True,**perf))
                    # Only the smoothed July law supplies frozen prospective rules.
                    if tag!='plan':continue
                    policies[f'{kind}_{tau}']=rules
                    for target,p in law.items():
                        results.append(dict(train=tag,target=target,kind=kind,tau=tau,
                                            **evaluate(p,res,refs,rc)))
                    if kind=='pure':
                        Y=D['y'][hold['August']]
                        atom=np.ravel_multi_index(tuple(x[hold['August']].T),(3,)*4)
                        labels=res.sum(2).argmax(1)[atom]
                        ca=res.sum(1).argmax(1)[atom]*.25
                        for j,r in enumerate(NAMES):
                            stats=audit(Y,labels,refs[j,atom],ca,rc[j,atom],price=PRICE,frac=.25,
                                      alpha=g.alpha,tau=tau,seed=241226)
                            tests.append(dict(tau=tau,reference=r,**stats))
        print(pd.DataFrame(optima[-8:])[['law','kind','tau','feasible','J','max_gap','worst_harm']].to_string(index=False),flush=True)
    for file,rows in [('floors',floors),('priced',optima),('transport',results),('audits',tests)]:
        pd.DataFrame(rows).to_csv(OUT/f'frontier_{file}.csv',index=False)
    (OUT/'frontier_certificates.json').write_text(json.dumps(cert,indent=2)+'\n')
    (OUT/'frontier_rules.json').write_text(json.dumps(policies,separators=(',',':'))+'\n')
    print(pd.DataFrame(results).query('target=="August"').to_string(index=False))
if __name__=='__main__':main()
