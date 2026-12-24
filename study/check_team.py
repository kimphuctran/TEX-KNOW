"""Cross-check summary tables, action traces and baseline agreement."""
from pathlib import Path
import pandas as pd
import numpy as np
from itertools import product
import sys,json
P=Path(__file__).resolve().parent/'results'
def test():
    end='_knit'
    load=lambda f:pd.read_csv(P/(f+end+'.csv'))
    df=load('team');a=load('audit_power')
    assert df.max_cost.le(df.cap+1e-10).all()
    assert ((df.soft_J-df.initial)<=1e-10).all()
    assert ((df.dp_nominal-df.nominal_J)<=1e-10).all()
    fix=df[df.actor=='repair']
    assert fix.gain.min()>=-1e-10
    assert np.max(abs(fix.J-fix.dp_J))<1e-10
    assert np.max(abs(fix.nominal_J-fix.dp_nominal))<1e-10
    aug=a[(a.environment=='August')&(a.frac==.25)].set_index('actor')
    np.testing.assert_allclose(aug.loc[['team','repair'],'pass_probability'],[.056005,.939455],atol=1e-6)
    assert aug.loc['team','q']==54 and aug.loc['repair','q']==55
    assert not aug.loc['team','eligible'] and aug.loc['repair','eligible']
    assert len(load('initialisations'))==40
    for actor,first,err in [('team',1,430),('repair',2,403)]:
        obj=json.loads((P/(actor+'_trace.json')).read_text())
        nodes=obj['nodes']
        assert obj['summary']['errors']==err and nodes[0]['action']==first
        seen=set()
        for row in product(range(3),repeat=4):
            i=0;s=[-1]*4
            for depth in range(5):
                seen.add(i); node=nodes[i];j=node['action']
                assert node['s']==s and node['priority']==depth%2
                assert node['label']==np.argmax(node['posterior'])
                a,b=node['proposals'][::1 if depth%2==0 else -1]
                assert j==(a if a!=-1 else b)
                others=[v for h,v in enumerate(node['scores']) if v is not None and h!=j+1]
                if others:assert abs(node['margin']-min(others)+node['scores'][j+1])<1e-10
                if j==-1:break
                assert s[j]==-1
                s[j]=row[j];i=node['children'][row[j]]
            else:raise AssertionError('policy failed to terminate')
        assert len(seen)==len(nodes)
    print('Team checks passed for all recorded comparisons and both complete August trees.')
if __name__=='__main__':test()
