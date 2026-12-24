"""Offline ontology and result checks, including negative tests. No records needed."""
import json
from pathlib import Path
from itertools import permutations
import pandas as pd
from rdflib import RDF, Literal
from ontology import TK, Catalog, read_graph, catalog, ancestors

def main():
    root=Path(__file__).parent
    data=root/'results'
    base=catalog()
    ordered=catalog('ordered')
    assert base.cuts==[140,200] and base.owners==['A','A','B','B']
    assert ordered.bits==(0,0,2,0) and base.bits==(0,0,0,0)
    assert ancestors([[],[0],[1],[2]])[-1]=={0,1,2}
    assert not ordered.ready(0,2) and ordered.ready(2,2)
    assert not ordered.closed(4) and ordered.closed(6)
    assert ordered.reviewer=='HumanReviewer'
    # Fixed version 1.0, using the workbook and permissions described in the study.
    for mutate in [
        lambda g:g.remove((TK.Yarn,TK.ownedBy,None)),
        lambda g:g.add((TK.Yarn,TK.ownedBy,TK.A)),
        lambda g:g.set((TK.Yarn,TK.cost,Literal(0))),
        lambda g:g.set((TK.Yarn,TK['index'],Literal(1))),
        lambda g:g.add((TK.Yarn,TK.usesField,TK.GSM)),
        lambda g:g.set((TK.field_yarn,TK.column,Literal('GSM'))),
        lambda g:g.set((TK.C_before_Y,TK.beforePanel,TK.Yarn)),
        lambda g:g.remove((TK.Ordered,TK.hasRule,None)),
        lambda g:g.set((TK.Middle,TK.minExclusive,Literal(141))),
        lambda g:g.set((TK.AugustReview,TK.authority,TK.A)),
        lambda g:g.remove((TK.Knitting,TK.usesMaterial,None))
    ]:
        g=read_graph()
        mutate(g)
        try: Catalog(g,'ordered')
        except ValueError: pass
        else: raise AssertionError('A malformed graph was accepted')
    g=read_graph()
    answer=list(g.query("""PREFIX tk: <https://kimphuctran.github.io/TEX-KNOW/ontology#>
        SELECT ?owner ?column ?prior WHERE {
          tk:Knitting tk:usesMaterial ?subject .
          ?p tk:about ?subject ; tk:ownedBy ?owner ; tk:usesField/tk:column ?column .
          tk:Ordered tk:hasRule ?r .
          ?r tk:afterPanel ?p ; tk:beforePanel ?prior .
        }"""))
    assert {(a,str(c),b) for a,c,b in answer}=={(TK.B,f,TK.Construction) for f in ('yarn','composition')}
    counts=json.loads((data/'ontology_checks.json').read_text())
    for name,c in [('base',base),('ordered',ordered)]:
        valid=[m for m in range(16) if c.closed(m)]
        h=sum(3**m.bit_count() for m in valid)
        pairs=sum(3**m.bit_count()*sum(c.ready(m,i) for i in range(4)) for m in valid)
        assert counts[name]==dict(histories=h,purchases=pairs)
    comp=counts['comparison']
    assert [comp[k] for k in ('tuples','label_changes','extra_panel','same_count')]==[81,0,1570,2730]
    df=pd.read_csv(data/'ontology_comparison.csv').set_index(['workflow','policy'])
    assert len(df)==10 and df.index.is_unique
    for name in ('base','ordered'):
        s=df.loc[name]
        assert s.loc['repair','errors']==403
        assert s.loc['team','errors']==430
        assert abs(s.loc['repair','loss']-s.loc['dp','loss'])<1e-12
        assert (s.eligible==((s.upper_gap<0)&(s.upper_harm/4300<=ordered.tau))).all()
        assert ((s.errors-s.loc['greedy','errors'])==(s.harm-s.benefit)).all()
    a,b=df.loc[('base','repair')],df.loc[('ordered','repair')]
    assert a.eligible and not b.eligible and (a.upper_harm,b.upper_harm)==(50,256)
    assert abs(b.loss-a.loss-.025*1570/4300)<1e-12
    e=pd.read_csv(data/'ontology_edges.csv')
    panels=[p['id'] for p in base.panels]
    assert len(e)==24 and set(e.cap)=={.5,1.}
    for _,group in e.groupby('cap'):
        assert len(group)==12 and set(zip(group.before,group.after))==set(permutations(panels,2))
    assert (e.exact_increment>=0).all() and (e.exact_increment<=e.exact_bound).all()
    assert ((e.exact_increment==e.exact_bound)==e.tight).all()
    assert ((e.cap==.5)&(e.overflow>0)).any() and not (e[e.cap==1].overflow>0).any()
    assert abs(e.upper_bound-(.025*(e.affected_mass-e.overflow)+e.overflow)).max()<1e-12
    e=e[e.cap==1]
    assert (e.exact_increment==0).sum()==5 and e.tight.sum()==6
    row=e[(e.before=='Construction') & (e.after=='Yarn')].iloc[0]
    assert row.tight and row.closure_match and row.identical_labels
    assert abs(row.exact_bound/row.scale-comp['fitted_DP_change'])<1e-12
    print(len(g),'triples. SPARQL join, 11 invalid graphs, paired audits and all 24 edge and budget bounds checked.')

if __name__=='__main__': main()
