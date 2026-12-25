"""Verify the published aggregates and exact discrete frontiers without row data."""
import itertools
import numpy as np
import pandas as pd

if __package__:
    from .channels import ROOT, ORDER, frontier, quantize
else:
    from channels import ROOT, ORDER, frontier, quantize


def brute(C,R):
    vals={}
    for choice in itertools.product(range(3),repeat=len(C)):
        y=np.arange(len(C))
        e=int(C.sum()-C[y,choice].sum())
        h=int(R.sum()-R[y,choice].sum())
        vals[h]=min(e,vals.get(h,10**9))
    best=10**9; points=[]
    for h,e in sorted(vals.items()):
        if e<best:points.append((h,e));best=e
    return points

def tests(out):
    def read(name):return pd.read_csv(out/(name+'.csv'))
    # Deterministic mathematical unit cases, no simulated production outcomes.
    simple=[([1,0,0],[1,0,0]),([0,2,1],[0,1,1]),([2,0,3],[2,0,0]),
            ([1,1,1],[0,1,0]),([4,3,2],[0,3,2]),([0,0,2],[0,0,0])]
    count=0
    for m in range(1,5):
        for ex in itertools.combinations_with_replacement(simple,m):
            C,R=np.array(ex).transpose(1,0,2)
            assert list(zip(*frontier(C,R)))==brute(C,R)
            count+=1
    print('Exhaustive agreement on',count,'mathematical DP unit cases.')
    assert np.array_equal(quantize(np.eye(3),4),np.array([[3,0],[0,3],[0,0]]))
    d=read('hard_cells')
    pareto=read('pareto')
    for cohort,df in d.groupby('cohort'):
        C=df[['y0','y1','y2']].to_numpy()
        R=df[['protected0','protected1','protected2']].to_numpy()
        pp=pareto[(pareto.cohort==cohort)&(pareto.channel=='H')]
        assert brute(C,R)==list(zip(pp.h,pp.errors))
    print('Hard-channel frontiers agree with enumeration on every cohort, including all 19,683 full-file label maps.')
    fitted=read('fitted')
    assert (fitted.requests==2*fitted.n).all() and (fitted.handoffs==fitted.n).all()
    assert np.allclose(fitted.J,fitted.errors/fitted.n+0.05,atol=1e-11,rtol=0)
    for cohort,df in fitted.groupby('cohort'):
        raw=df[df.decoder=='historical'].errors.item()
        assert (df.h-df.corrections==df.errors-raw).all()
        assert (df.seen_july_errors+df.unobserved_july_errors==df.errors).all()
        D=read('floors').query('cohort==@cohort').set_index('channel')
        for row in df.itertuples():
            ch={'P_plain':'P','X_plus_P':'X'}.get(row.channel,row.channel)
            f=D.loc[ch]
            assert row.errors>=f.oracle_errors and row.h>=f.min_h
            if row.h<=f.cap_h:assert row.errors>=f.constrained_errors
    # In a refinement chain, a finer file partition can always mimic a
    # coarser deterministic decision, including its protected count.
    for cohort,df in pareto.groupby('cohort'):
        previous=None
        n=fitted[fitted.cohort==cohort].n.iloc[0]
        for ch in ['strings']+ORDER:
            curve=df[df.channel==ch]
            assert len(curve)>0 and (np.diff(curve.h)>0).all() and (np.diff(curve.errors)<0).all()
            errors=np.full(n+1,n+1)
            for row in curve.itertuples():errors[row.h:]=row.errors
            if previous is not None:assert (errors>=previous).all()
            previous=errors
    base=fitted.query("cohort=='August' and decoder=='cell' and channel=='H'").iloc[0]
    assert (base.errors,base.h,base.corrections,base.disagreements)==(494,160,42,222)
    diff=read('within_decoder')
    assert len(diff)==360 and (diff.groupby(['cohort','decoder']).size()==15).all()
    assert not diff.duplicated(['cohort','decoder','candidate','reference']).any()
    assert len(read('seed_runs').seed.unique())==10
    for row in diff.itertuples():
        group=fitted[(fitted.cohort==row.cohort)&(fitted.decoder==row.decoder)].set_index('channel')
        assert row.delta_errors==group.loc[row.candidate,'errors']-group.loc[row.reference,'errors']
    assert (read('within_decoder').delta_errors==read('within_decoder').h-read('within_decoder').corrections).all()
    ad=read('adaptive_control')
    assert (ad.max_path<=ad.cap).all() and len(ad)==36
    assert np.allclose(ad.J,(ad.errors+ad.price*ad.requests/4)/ad.n,rtol=0,atol=1.e-11)
    assert (ad.requests==sum(i*ad[f'n_{i}_queries'] for i in range(5))).all()
    for cohort,df in ad.groupby('cohort'):
        f=df.query("method=='fixed_CY' and cap==0.5").iloc[0]
        a=df.query("method=='dp' and cap==0.5").iloc[0]
        assert a.requests==f.requests==2*f.n and a.switches==f.switches==f.n
        prefix=df.query("method=='prefix_full'").sort_values('cap')
        assert prefix.iloc[0].errors==f.errors
        assert np.allclose(prefix.errors.diff().iloc[1:],(prefix.harm_vs_previous_prefix-prefix.benefit_vs_previous_prefix).iloc[1:])
    print('All fixed costs, pairing identities, ceilings, prefixes and bounds verified.')

if __name__=='__main__':
    tests(ROOT/'results')
