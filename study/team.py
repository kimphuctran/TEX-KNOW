"""Cooperative tabular reinforcement learning for conditional panel purchase.

The model is estimated from planning records only. Run from study/ with
python team.py ../input or python team.py ../input --knit-only.
All panel outcomes and held-out labels are retrospective.
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import softmax
import experiment as exp
from policy_replay import singleton_outputs, Design
OUT=exp.OUT
STEPS=64
ETA=4.
SEED=241226

class Team:
    def __init__(self,x,y,k,cost,cap=1.,price=.1,graph=None):
        self.k,self.n,self.cap,self.price=k,len(cost),cap,price
        self.d=d=Design(x,y,k,cost)
        self.states=ss=sorted([s for states in d.states for s in states],key=lambda s:sum(z!=k for z in s))
        self.ix=ix={s:i for i,s in enumerate(ss)}
        self.s=np.asarray(ss)
        self.depth=(self.s!=k).sum(1)
        self.layers=[np.flatnonzero(self.depth==i) for i in range(self.n,-1,-1)]
        self.first=self.depth%2
        n=self.n; m=len(ss)
        c=self.cost=np.array(cost)/sum(cost)
        self.spent=(self.s!=k)@c
        self.feas=feas=np.column_stack([np.ones(m,bool),
                (self.s==k)&(self.spent[:,None]+c[None,:]<=cap+1e-12)])
        self.active=self.spent<=cap+1e-12
        self.terminal=np.asarray([d.label[s] for s in ss])
        self.stop=np.array([d.stop[s]/(d.mass[s]*d.total*1000) for s in ss])
        self.ch=np.zeros((m,n,k),int)
        self.prob=np.zeros((m,n,k))
        for i,s in enumerate(ss):
            for j,children in d.next[s].items():
                self.ch[i,j]=[ix[t] for t in children]
                self.prob[i,j]=[d.mass[t]/d.mass[s] for t in children]
        # Public histories include only purchased messages. A predicted
        # class of zero is observed and must unlock the same panels as any other.
        self.owner=(np.arange(n)>=n//2).astype(int)
        if graph is not None:
            if list(cost)!=graph.cost: raise ValueError('Cost mismatch')
            self.owner=np.array(['AB'.index(a) for a in graph.owners])
            for i,s in enumerate(ss):
                mask=sum(1<<j for j,z in enumerate(s) if z!=k)
                self.active[i]&=graph.closed(mask)
                for j in range(n):
                    feas[i,j+1]&=self.active[i] and graph.ready(mask,j)
        # Pass is always available, including in unused array slots.
        self.mask=[feas.copy(),feas.copy()]
        for g in range(2):
            self.mask[g][:,1:]&=self.owner==g
        self.x,self.y=x,y

    def evaluate(self,policy):
        """Conditional critic under the supplied continuation, including stop."""
        q=np.zeros_like(policy); q[:,0]=self.stop
        v=np.zeros(len(q))
        for rows in self.layers:
            q[rows,1:]=self.price*self.cost+(self.prob[rows]*v[self.ch[rows]]).sum(-1)
            v[rows]=np.sum(q[rows]*policy[rows],axis=1)
        return q,v

    def combine(self,actors):
        if len(actors)==1:return actors[0]
        a,b=actors
        # A non-pass proposal by the priority owner wins a simultaneous conflict.
        hi=np.where((self.first==0)[:,None],a,b)
        lo=np.where((self.first==0)[:,None],b,a)
        p=hi.copy()
        p[:,0]=0
        return p+hi[:,[0]]*lo

    def conditional(self,g,q,other):
        priority=q.copy()
        priority[:,0]=(q*other).sum(1)
        # When the other owner has priority it can pre-empt this actor.
        secondary=(q[:,1:]*other[:,1:]).sum(1,keepdims=True)+other[:,[0]]*q
        return np.where((self.first==g)[:,None],priority,secondary)

    def train(self,solo=False,seed=None,reverse=False,steps=STEPS):
        """Sequential actor updates with a frozen on-policy critic in each sweep."""
        self.first=(self.depth+int(reverse))%2
        masks=[self.feas] if solo else self.mask
        rng=np.random.default_rng(seed)
        logits=[np.where(mask,0. if seed is None else rng.normal(0,.1,mask.shape),-np.inf)
                for mask in masks]
        pi=[softmax(z,axis=1) for z in logits]
        init=None
        last=None
        for t in range(steps+1):
            prob=self.combine(pi)
            q,v=self.evaluate(prob)
            if t==0:init=v[0]
            if last is not None:assert np.max((v-last)[self.active])<1e-10
            if t==steps:break
            last=v
            for g in range(len(pi)):
                loss=q if solo else self.conditional(g,q,pi[1-g])
                logits[g]-=ETA*loss
                pi[g]=softmax(logits[g],axis=1)
        # The deployed policy is deterministic. Score the rounded joint rule afresh.
        b=np.column_stack([p.argmax(1) for p in pi])
        pure=self.combine([np.eye(self.n+1)[bg] for bg in b.T])
        actions=pure.argmax(1)
        assert np.all(self.feas[np.arange(len(actions)),actions])
        pure_q,pure_v=self.evaluate(pure)
        return dict(actions=actions,bids=b,q=pure_q,v=pure_v,initial=init,
                    soft_J=v[0],nominal_J=pure_v[0],priority=self.first.copy())

    def repair(self,t):
        """One simultaneous policy improvement and independent pathwise credit check."""
        # Exact argmin with the same tie convention as Design.plan(). Freeze
        # the *old* action at every child so this cannot become optimal DP.
        d=self.d
        value={}
        actions=np.zeros(len(self.s),int)
        price=int(round(1000*self.price))
        for i in reversed(range(len(self.s))):
            if not self.active[i]:continue
            s=self.states[i]
            q={0:d.stop[s]}
            for j,children in d.next[s].items():
                if self.feas[i,1+j]:
                    q[j+1]=d.mass[s]*price*d.c[j]+sum(value[t0] for t0 in children)
            value[s]=q[t['actions'][i]]
            actions[i]=min(q,key=lambda a:(q[a],a))
        assert abs(value[d.root]/d.scale-t['nominal_J'])<1e-10
        bids=np.zeros((len(actions),2),int)
        own=np.where(actions>0,self.owner[actions-1],0)
        bids[np.arange(len(actions)),own]=actions
        q,v=self.evaluate(np.eye(self.n+1)[actions])
        assert (v[self.active]<=t['v'][self.active]+1e-10).all()
        reach=np.zeros(len(v)); reach[0]=1.
        for rows in self.layers[::-1]:
            for i in rows[reach[rows]>0]:
                a=actions[i]
                if a:reach[self.ch[i,a-1]]+=reach[i]*self.prob[i,a-1]
        adv=t['v']-t['q'][np.arange(len(v)),actions]
        assert abs(reach@adv-(t['nominal_J']-v[0]))<1e-10
        return dict(actions=actions,bids=bids,q=q,v=v,initial=t['initial'],
                    soft_J=t['soft_J'],nominal_J=v[0],priority=t['priority'],
                    gain=reach@adv,root_gain=adv[0])

    def compile(self,trained,explain=False):
        """Materialise every possible transcript, irrespective of test-set support."""
        nodes=[]; n=self.n;k=self.k
        labels=np.full((k,)*n,-1);spend=np.full((k,)*n,-1.)
        def visit(i):
            s=self.s[i]; a=int(trained['actions'][i])-1
            where=tuple(slice(None) if v==k else int(v) for v in s)
            ix=len(nodes)
            node={'s':[int(z) if z<k else -1 for z in s],'action':a,
                  'priority':int(trained['priority'][i]),'proposals':(trained['bids'][i]-1).tolist(),
                  'label':int(self.terminal[i]),'children':[]}
            nodes.append(node)
            if explain:
                sel=((self.x==s)|(s==k)).all(axis=1)
                cnt=np.bincount(self.y[sel],minlength=k)
                pseudo=len(self.y)*.01/k**(self.depth[i]+1)
                mass=.99*cnt+pseudo
                post=mass/mass.sum()
                assert np.isclose(1-post.max(),self.stop[i])
                assert node['label']==np.argmax(post)
                scores=[float(z) if ok else None for z,ok in zip(trained['q'][i],self.feas[i])]
                alt=[v for j,v in enumerate(scores) if v is not None and j!=a+1]
                margin=min(alt)-scores[a+1] if alt else None
                node.update(scores=scores,support=int(sel.sum()),posterior=post.tolist(),margin=margin)
            b=node['proposals'];first=node['priority']
            assert a==(b[0] if len(b)==1 else b[first] if b[first]>=0 else b[1-first])
            if a<0:
                assert np.all(labels[where]==-1)
                labels[where]=self.terminal[i];spend[where]=self.spent[i]
            else:
                assert s[a]==k and self.feas[i,a+1]
                node['children']=[visit(int(j)) for j in self.ch[i,a]]
            return ix
        visit(0)
        assert (labels>=0).all() and (spend>=0).all() and spend.max()<=self.cap+1e-12
        ind=tuple(self.x.T)
        val=(labels[ind]!=self.y).mean()+self.price*spend[ind].mean()
        assert abs(.99*val+.01*(1-1/k+self.price*spend.mean())-trained['nominal_J'])<1e-10
        return labels,spend,nodes

def main(root,offline):
    from release_audit import audit
    rows=[];audits=[];stress=[]; traces={}
    for tag in (['knit'] if offline else ['knit','hyd','gas']):
        data=exp.textile(root) if tag=='knit' else dict(np.load(root/(tag+'.npz')))
        y=data['y']
        from ontology import catalog
        graph=catalog() if tag=='knit' else None
        for train,val,hold in exp.splits(tag,data):
            x,k=singleton_outputs(data,train)
            assert not (train&val).any()
            for cap in exp.CAPS:
                for price in exp.PRICES:
                    env=Team(x[val],y[val],k,data['cost'],cap,price,graph)
                    plans=env.d.plan(cap,price,graph)
                    focal=(cap==1 and price==.1)
                    for name in (['team','repair','solo','reverse'] if focal else ['team','repair','solo']):
                        t=env.repair(raw) if name=='repair' else env.train(solo=name=='solo',reverse=name=='reverse')
                        if name=='team':raw=t
                        pred,cost,nodes=env.compile(t,explain=focal and name in ('team','repair'))
                        assert t['nominal_J']>=plans['dp']['nominal_J']-1e-10
                        for z,mask in hold.items():
                            assert not ((train|val)&mask).any()
                            idx=tuple(x[mask].T)
                            a=pred[idx];ca=cost[idx];gy=plans['greedy']
                            ref=gy['pred'][idx]; cr=gy['cost'][idx]
                            err=int((a!=y[mask]).sum());J=err/len(a)+price*ca.mean()
                            row=dict(dataset=tag,environment=z,actor=name,cap=cap,price=price,n=len(a),
                                errors=err,spend=ca.mean(),J=J,ref_errors=int((ref!=y[mask]).sum()),
                                ref_spend=cr.mean(),ref_J=(ref!=y[mask]).mean()+price*cr.mean(),
                                dp_J=(plans['dp']['pred'][idx]!=y[mask]).mean()+price*plans['dp']['cost'][idx].mean(),
                                dp_nominal=plans['dp']['nominal_J'],max_cost=cost.max(),nodes=len(nodes),
                                gain=t.get('gain',0.),root_gain=t.get('root_gain',0.),first=nodes[0]['action'],initial=t['initial'],soft_J=t['soft_J'],nominal_J=t['nominal_J'])
                            rows.append(row)
                            if focal and name in ('team','repair'):
                                gate=[]
                                for f in [.1,.25,.5,1.]:
                                    au=audit(y[mask],a,ref,ca,cr,price=price,frac=f,seed=SEED)
                                    assert abs(au['gap']-J+row['ref_J'])<1e-10
                                    gate.append(dict(au,frac=f))
                                    audits.append(dict(gate[-1],dataset=tag,environment=z,actor=name))
                                if z=='August':traces[name]=dict(nodes=nodes,summary=row,audit=gate)
                    if focal:
                        for seed in range(SEED,SEED+10):
                            for name in ['team','solo']:
                                t=env.train(solo=name=='solo',seed=seed)
                                pred,cost,_=env.compile(t)
                                for z,mask in hold.items():
                                    idx=tuple(x[mask].T)
                                    J=(pred[idx]!=y[mask]).mean()+price*cost[idx].mean()
                                    stress.append(dict(dataset=tag,environment=z,actor=name,seed=seed,
                                        J=J,nominal_J=t['nominal_J'],soft_J=t['soft_J']))
            print('Finished',tag,list(hold),flush=True)
    suffix='_knit' if offline else ''
    d=pd.DataFrame(rows)
    d.to_csv(OUT/('team'+suffix+'.csv'),index=False)
    pd.DataFrame(audits).to_csv(OUT/('release'+suffix+'.csv'),index=False)
    pd.DataFrame(stress).to_csv(OUT/('initialisations'+suffix+'.csv'),index=False)
    print(d[(d.cap==1)&(d.price==.1)][['environment','actor','errors','J','ref_J','dp_J','nominal_J','soft_J','nodes']].round(5).to_string(index=False))
    enc=lambda x:x.item() if hasattr(x,'item') else str(x)
    web=Path(__file__).resolve().parents[1]
    js=''
    for name,var in [('team','TEX_TEAM'),('repair','TEX_REPAIRED')]:
        text=json.dumps(traces[name],default=enc,ensure_ascii=True,allow_nan=False,indent=2)
        (OUT/(name+'_trace.json')).write_text(text+'\n')
        js+='window.'+var+'='+text+';\n'
    if web.exists():(web/'team-data.js').write_text(js)

if __name__=='__main__':main(Path(sys.argv[1] if len(sys.argv)>1 else '../input'),'--knit-only' in sys.argv)
