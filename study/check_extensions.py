"""Verify the TEX-KNOW follow-up comparisons using aggregate tables alone."""
from csv import DictReader
from fractions import Fraction as F
from pathlib import Path
from math import isclose
from controls.summary import summary

ROOT = Path(__file__).resolve().parent / 'results'


def read(stem):
    with (ROOT / (stem + '.csv')).open(newline='',encoding='utf-8') as f:
        return list(DictReader(f))


def close(a,b):
    if not isclose(float(a),float(b),rel_tol=0,abs_tol=1e-10):
        raise ValueError((a,b))


def check():
    data = read('reference_strata')
    assert len(data) == 15
    cells = {(r['group'],int(r['first_day']),int(r['last_day'])):r for r in data}
    groups = ('all','new_code','other')
    periods = [(i,i+6) for i in (1,8,15,22)]
    add = ('n','errors_A1','changes_L0_G1','both','left','entered','neither',
           'h_L0','h_G1','h_P0','b_L0','b_G1','b_P0','change_h')
    for r in data:
        assert int(r['entered'])-int(r['left']) == int(r['change_h']) == int(r['h_G1'])-int(r['h_L0'])
        assert sum(int(r[k]) for k in ('both','left','entered','neither')) == int(r['errors_A1'])
        for ref in ('L0','G1','P0'):
            rate=F(int(r['h_'+ref]),int(r['n']))
            close(rate,r['rate_'+ref])
            assert (r['meets_census_'+ref]=='True') == (rate <= F(1,50) and float(r['gap_'+ref])<0)
    for k in add:
        for g in groups:
            assert sum(int(cells[g,i,j][k]) for i,j in periods)==int(cells[g,1,28][k])
        for i,j in [(1,28)]+periods:
            assert sum(int(cells[g,i,j][k]) for g in groups[1:])==int(cells['all',i,j][k])
    assert [int(cells[g,1,28]['change_h']) for g in groups]==[169,89,80]
    def reversal(r):
        return r['meets_census_L0']=='True' and r['meets_census_G1']=='False'
    assert all(reversal(cells['all',i,j]) for i,j in periods)
    assert sum(reversal(cells[g,i,j]) for g in groups[1:] for i,j in periods)==6

    cost={(r['cohort'],r['access'],r['method']):r for r in read('access_cost')}
    for r in cost.values():
        n=int(r['n'])
        assert int(r['requests'])==int(r['requests_A'])+int(r['requests_B'])
        assert int(r['switches'])>=int(r['both_owners'])
        close(F(int(r['requests']),4*n),r['spend'])
        close(F(int(r['errors']),n)+F(int(r['requests']),40*n),r['loss'])
    for cohort,errors in [('August',[376,494,403]),('August_new',[125,167,136])]:
        assert [int(cost[cohort,'ordered',k]['errors']) for k in ('raw_pair','message_pair','coordinated')]==errors
        for access in ('base','ordered'):
            for k in ('errors','requests','switches'):
                assert len({cost[cohort,access,m][k] for m in ('coordinated','single','dp')})==1
    extra_cost, extra_pairs = summary()
    pairs=read('access_pair')
    assert len(cost)==28+len(extra_cost) and len(pairs)==6+len(extra_pairs)
    assert len({(r['cohort'],r['candidate'],r['reference']) for r in pairs})==len(pairs)
    for expected in extra_cost:
        actual=cost[expected['cohort'],'ordered',expected['method']]
        for name,value in expected.items():
            if name in ('spend','loss'):close(actual[name],value)
            else:assert actual[name]==str(value)
    for actual,expected in zip(pairs[6:],extra_pairs):
        assert actual=={k:str(v) for k,v in expected.items()}
    for r in pairs:
        assert 0<=int(r['harm'])+int(r['benefit'])<=int(r['disagreements'])<=int(r['n'])
        a,b=[cost[r['cohort'],'ordered',r[k]] for k in ('candidate','reference')]
        assert int(a['errors'])-int(b['errors']) == int(r['harm'])-int(r['benefit'])
        for k in ('requests','switches'):
            assert int(a[k])-int(b[k])==int(r['extra_'+k])
    audits={r['reference']:r for r in read('paired_audit') if r['candidate']=='A1'}
    a=cost['August','ordered','coordinated']
    for r in read('access_switch'):
        k=r['reference']
        ref=cost['August','ordered',k]
        audit=audits['G1' if k=='greedy' else k]
        delta=int(a['switches'])-int(ref['switches'])
        assert delta==int(r['extra_switches'])
        price=F(int(a['requests'])-int(ref['requests']),40)
        upper=int(audit['upper_harm'])-int(audit['lower_benefit'])+price
        truth=int(audit['harm'])-int(audit['benefit'])+price
        close(upper,r['split_upper_times_n'])
        close(truth,r['census_gap_times_n'])
        close(upper/4300,audit['upper_gap'])
        assert -upper/delta==F(r['split_price_cutoff_exact'])
        close(-truth/delta,r['census_price_cutoff'])
    production = {r['split']:r for r in read('textile_counts')}['August']
    outcomes={(r['contrast'],int(r['flag'])):r for r in read('outcome_check')}
    for contrast in ('G1','L0','P0','GSM_error'):
        subset = [outcomes[contrast,f] for f in (0,1)]
        for field,target in [('n','rows'),('positive','positive'),('unknown','unknown')]:
            assert sum(int(r[field]) for r in subset)==int(production[target])
        for r in subset:
            p,z,u,n=[int(r[field]) for field in ('positive','zero','unknown','n')]
            assert n==p+z+u
            close(F(p,p+z),r['observed_rate'])
            close(F(p,n),r['lower'])
            close(F(p+u,n),r['upper'])
        assert int(subset[1]['n']) == (403 if contrast=='GSM_error' else int(audits[contrast]['m']))
    assert [int(outcomes[k,1]['positive']) for k in ('G1','GSM_error')]==[13,7]
    print('Passed: strata, role switches, matched pairs, price thresholds and separate rejection counts.')


if __name__ == '__main__':
    check()
