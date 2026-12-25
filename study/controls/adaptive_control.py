#!/usr/bin/env python3
"""Separate changes in the request policy from hard-message classification.

Uses the TEX-KNOW study files at f7ff012c18c04f6ebce3d1621970e2a08299906a
and a local study/data/knit.csv.gz generated from the source workbook.
From the repository root run python study/controls/adaptive_control.py.
Only aggregate comparisons are written to controls/results.

Codes M,C,Y,S denote machine, construction, yarn and stitch. A two-step rule
C:YYS queries C and then Y,Y,S for first messages 0,1,2 respectively. Fixed
subsets and adaptive trees use exactly the same terminal July lookup. All
statistics are descriptive and conditional on the reused August archive.

"prefix_full" forces the B=1 optimum to stop by the current cap, without
re-optimising its earlier purchases. "dp" re-optimises the entire tree at
the current cap. "previous_prefix" names the immediately shorter prefix
(or fixed CY at cap=0.5). Costs count each panel once, ignoring extra fees
for transfers. "switches" follows the stored action order, with fixed sets
read in canonical M,C,Y,S order. planned_J is evaluated on the smoothed July
model. For all contrasts the candidate is the method in the current row.
"""
import argparse
from contextlib import chdir
from functools import lru_cache
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import numpy as np
import pandas as pd

CODES = 'MCYS'
PRICE = .1


def load_data(study):
    """Original modules create a relative results/ on import. Sandbox it."""
    old_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(study))
    try:
        with TemporaryDirectory() as tmp, chdir(tmp):
            Path('results').mkdir(exist_ok=True)
            import experiment as exp
            from policy_replay import singleton_outputs, Design
            from ontology import catalog
            graph = catalog('ordered')
            data = exp.textile(None)
            train, july, hold = next(exp.splits('knit', data))
            assert (train.sum(), july.sum(), hold['August'].sum(),
                    hold['August_new'].sum()) == (4401, 3868, 4300, 1168)
            assert not (train & july | train & hold['August'] |
                        july & hold['August']).any()
            assert np.all(~hold['August_new'] | hold['August'])
            x,k = singleton_outputs(data, train)
            assert [v['id'] for v in graph.panels] == [
                'Machine','Construction','Yarn','Stitch']
            assert graph.bits == (0,0,2,0) and graph.cost == [1,1,1,1]
            assert graph.owners == ['A','A','B','B']
            assert graph.price == PRICE and k == 3
            d = Design(x[july], data['y'][july], k, graph.cost)
            return graph, d, x, data['y'], july, hold
    finally:
        sys.path.pop(0)
        sys.dont_write_bytecode = old_bytecode


def fixed(d, mask):
    """A fixed panel set, with C before Y, and unconditional priced score."""
    assert not mask & 4 or mask & 2
    table = np.empty((d.k,)*d.n, int)
    for row in np.ndindex(table.shape):
        state = tuple(v if mask & (1<<i) else d.k for i,v in enumerate(row))
        table[row] = d.label[state]
    score = d.fixed_error[mask] + 100*d.spend[mask]*d.den
    name = ''.join(v for i,v in enumerate(CODES) if mask & (1<<i)) or 'stop'
    return name, score, table, np.full_like(table,mask)


def two_step(d, graph):
    """Enumerate all legal deterministic queries at depth exactly two."""
    choices = []
    for first in range(d.n):
        if not graph.ready(0,first):
            continue
        options = [j for j in range(d.n) if graph.ready(1<<first,j)]
        for follow in product(options,repeat=d.k):
            # All paths cost 0.50. d.stop is unconditional, in d.scale units.
            score = 200*d.den
            for z,j in enumerate(follow):
                s = d.next[d.root][first][z]
                score += sum(d.stop[t] for t in d.next[s][j])
            choices.append((score,first,follow))
    assert len(choices) == 2**3 + 3**3 + 2**3
    return choices


def tree_table(d, choice):
    score, first, follow = choice
    pred = np.empty((d.k,)*d.n, int)
    masks = np.empty_like(pred)
    for row in np.ndindex(pred.shape):
        s = d.next[d.root][first][row[first]]
        j = follow[row[first]]
        pred[row] = d.label[d.next[s][j][row[j]]]
        masks[row] = (1<<first) | (1<<j)
    rule = CODES[first]+':'+''.join(CODES[j] for j in follow)
    return rule,score,pred,masks


def reconstruct_dp(d, graph, limit, stop_after):
    """Choose actions at horizon limit. Stop after at most stop_after purchases."""
    @lru_cache(None)
    def solve(s):
        mask = sum(1<<j for j,v in enumerate(s) if v!=d.k)
        assert graph.closed(mask)
        best = d.stop[s], -1
        if d.spend[mask] < limit:
            for j,children in d.next[s].items():
                if graph.ready(mask,j):
                    cost=100*d.mass[s]+sum(solve(t)[0] for t in children)
                    best=min(best,(cost,j))
        return best
    table = np.empty((d.k,)*d.n, int)
    masks = np.empty_like(table)
    traces={}
    for row in np.ndindex(table.shape):
        s=d.root
        path=[]
        while len(path)<stop_after:
            j=solve(s)[1]
            if j<0: break
            path.append(j)
            s=d.next[s][j][row[j]]
        traces[row]=tuple(path)
        table[row]=d.label[s]
        masks[row]=sum(1<<j for j in path)
    # Derive unconditional objective via distinct leaves, independently
    # of the untruncated optimum.
    leaves={tuple(row[j] if j in path else d.k for j in range(4))
            for row,path in traces.items()}
    score=sum(d.stop[s]+100*d.mass[s]*sum(v!=d.k for v in s) for s in leaves)
    assert sum(d.mass[s] for s in leaves)==d.den
    if limit==stop_after: assert score==solve(d.root)[0]
    return (trace_name(traces), score, table, masks), traces


def trace_name(traces):
    first=next(iter(traces.values()))[0]
    assert all(v[0]==first and len(v)>=2 for v in traces.values())
    follow=[]
    for z in range(3):
        second={v[1] for row,v in traces.items() if row[first]==z}
        assert len(second)==1
        follow.append(CODES[second.pop()])
    return CODES[first]+':'+''.join(follow)


def plan(d,graph,cap):
    """Selection uses only the smoothed July model and integer scores."""
    limit=int(cap*4)
    legal = [m for m in range(16) if graph.closed(m) and d.spend[m]<=limit]
    assert len(legal) == {2:8,3:11,4:12}[limit]
    masks={m:fixed(d,m) for m in legal}
    best=min(legal,key=lambda m:(masks[m][1],d.spend[m],m))
    best2=min((m for m in legal if d.spend[m]==2),key=lambda m:(masks[m][1],m))
    solved=d.plan(cap,PRICE,graph)
    assert solved['fixed']['fixed_mask']==best
    assert np.array_equal(solved['fixed']['pred'],masks[best][2])
    arms={'fixed_CY':masks[6], 'fixed_best':masks[best]}
    if cap==.5:
        assert best==best2
        # A fixed subset appears as a constant second choice in this search.
        choices=two_step(d,graph)
        after_c=[v for v in choices if v[1]==1]
        after_c_B=[v for v in after_c if set(v[2]) <= {2,3}]
        assert len(after_c)==27 and len(after_c_B)==8
        arms['two_C_then_B']=tree_table(d,min(after_c_B))
        arms['two_C_first']=tree_table(d,min(after_c))
        arms['two_any']=tree_table(d,min(choices))
        assert min(choices)[0]<=masks[best2][1]
        assert min(after_c)[0]<=min(after_c_B)[0]<=masks[6][1]
        cy=tree_table(d,next(c for c in choices if c[1:]==(1,(2,2,2))))
        assert cy[1]==masks[6][1] and np.array_equal(cy[2],masks[6][2])
    p=solved['greedy']
    assert p['first']==3 and np.all(p['masks']==8)
    arms['greedy']=masks[8]
    assert np.array_equal(p['pred'],masks[8][2])
    paths={}
    arms['dp'],paths['dp']=reconstruct_dp(d,graph,limit,limit)
    arms['prefix_full'],paths['prefix_full']=reconstruct_dp(d,graph,4,limit)
    for i,k in ((2,'pred'),(3,'masks')):
        assert np.array_equal(arms['dp'][i],solved['dp'][k])
        if limit==2:
            assert np.array_equal(arms['dp'][i],arms['two_any'][i])
            assert np.array_equal(arms['prefix_full'][i],masks[6][i])
    assert abs(arms['dp'][1]/d.scale-solved['dp']['nominal_J'])<1e-12
    assert all(arms['dp'][1]<=a[1] for a in arms.values())
    # Canonical sorted order for fixed sets. Every selected two-step tree
    # on this archive starts with C and follows it with either Y or S.
    for arm,(rule,score,pred,mask) in arms.items():
        if arm not in paths:
            paths[arm]={row:tuple(i for i in range(4) if mask[row]&(1<<i))
                        for row in np.ndindex(mask.shape)}
        if arm.startswith('two_'): assert trace_name(paths[arm])==rule
        for row,path in paths[arm].items():
            checked=0
            for i in path:
                assert graph.ready(checked,i)
                checked|=1<<i
            assert checked==mask[row]
    assert all(path[:2]==(1,2) for path in paths['prefix_full'].values())
    if cap>=.75:
        assert paths['dp']==paths['prefix_full']
        assert np.array_equal(arms['dp'][2],arms['prefix_full'][2])
    return arms, paths, len(legal)


def rows(graph,d,x,y,july,hold):
    plans={cap:plan(d,graph,cap) for cap in (.5,.75,1.)}
    for group,idx in hold.items():
        n=int(idx.sum())
        previous=None
        for cap,(arms,paths,n_fixed) in plans.items():
            actual={}
            histograms={}
            for arm,(rule,score,pred,masks) in arms.items():
                counts = np.asarray(d.spend)[masks]
                assert counts.max()<=4*cap
                assert all(graph.closed(int(m)) for m in np.unique(masks))
                if arm.startswith('two_') or arm=='fixed_CY':
                    assert np.all(counts==2)
                jp=tuple(x[july].T)
                # Independent replay of nominal objectives including uniform mass.
                empirical=(pred[jp]!=y[july]).mean()+PRICE*counts[jp].mean()/4
                uniform=1-1/d.k+PRICE*counts.mean()/4
                assert abs(score/d.scale-(.99*empirical+.01*uniform))<1e-12
                ap=tuple(x[idx].T)
                labels,req=pred[ap],counts[ap]
                err=labels!=y[idx]
                hist=np.bincount(req,minlength=5)
                assert hist.sum()==n and hist@np.arange(5)==req.sum()
                path_counts={}
                switch=0
                for row in x[idx]:
                    trace=paths[arm][tuple(row)]
                    key=''.join(CODES[j] for j in trace)
                    path_counts[key]=path_counts.get(key,0)+1
                    owners=[graph.owners[j] for j in trace]
                    switch+=sum(a!=b for a,b in zip(owners,owners[1:]))
                histograms[arm]='|'.join(f'{k}:{v}' for k,v in sorted(path_counts.items()))
                actual[arm]=(labels,err,req,switch)
            if previous is None: previous=actual['fixed_CY']
            for arm,(labels,err,req,switch) in actual.items():
                rule,score,pred,masks=arms[arm]
                hist=np.bincount(req,minlength=5)
                r=dict(cohort=group,n=n,cap=cap,price=PRICE,method=arm,
                       first_two_or_fixed=rule,n_legal_fixed=n_fixed,planned_J=score/d.scale,
                       errors=int(err.sum()),requests=int(req.sum()),spend=req.mean()/4,
                       max_path=np.asarray(d.spend)[masks].max()/4,
                       J=err.mean()+PRICE*req.mean()/4,switches=switch,
                       path_counts=histograms[arm])
                r.update({f'n_{q}_queries':v for q,v in enumerate(hist)})
                refs={key:actual[key] for key in ('fixed_CY','fixed_best','dp')}
                refs['previous_prefix']=previous
                for ref,(base,wrong,q,baseline_switch) in refs.items():
                    h=int(np.sum(err&~wrong))
                    b=int(np.sum(~err&wrong))
                    delta=int((req-q).sum())
                    assert h-b==err.sum()-wrong.sum()
                    for key,v in [('disagreements',int((labels!=base).sum())),
                                  ('harm',h),('benefit',b),('extra_requests',delta),
                                  ('extra_switches',switch-baseline_switch),
                                  ('delta_J',(h-b+PRICE*delta/4)/n)]:
                        r[key+'_vs_'+ref]=v
                yield r
            previous=actual['prefix_full']


def run(study,out):
    study,out=Path(study).resolve(),Path(out).resolve()
    if out in (study,study/'data',study/'results'):
        raise ValueError('Use a distinct output directory for matched controls.')
    frame=pd.DataFrame(rows(*load_data(study)))
    assert len(frame)==36
    check=frame.query("cohort=='August' and cap==1").set_index('method')
    assert (check.at['fixed_CY','errors'],check.at['dp','errors'],
            check.at['dp','extra_requests_vs_fixed_CY'])==(494,403,703)
    assert (check.at['dp','harm_vs_fixed_CY'],check.at['dp','benefit_vs_fixed_CY'])==(18,109)
    out.mkdir(exist_ok=True,parents=True)
    frame.to_csv(out/'adaptive_control.csv',index=False)
    return frame


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parent
    parser.add_argument('--study',type=Path,default=root.parent)
    parser.add_argument('--out',type=Path,default=root/'results')
    args=parser.parse_args()
    result=run(args.study,args.out)
    print(result.iloc[:,:15].to_string(index=False))
