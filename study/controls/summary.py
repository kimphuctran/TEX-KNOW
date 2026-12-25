"""Project matched-control aggregates onto the public access table schemas.

Rows are paired on the same records within a cohort. All July_ET_* methods
purchase construction and yarn. The four adaptive contrasts keep the same
July hard-message decoder. The original coordinated method is the full tree.
"""
from csv import DictReader
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COHORTS = ('August', 'August_new')


def summary(folder=ROOT/'results'):
    def read(name):
        with (folder/(name+'.csv')).open(newline='',encoding='utf-8') as f:
            return [r for r in DictReader(f) if r['cohort'] in COHORTS]

    def cost(cohort, method, n, errors, requests, n_a, switches, both):
        spend = requests/(4*n)
        return dict(cohort=cohort, access='ordered', method=method, n=n,
                    errors=errors, spend=spend, loss=errors/n + .10*spend,
                    requests=requests, requests_A=n_a, requests_B=requests-n_a,
                    switches=switches, both_owners=both)

    def contrast(row, candidate, reference, against=None):
        def get(k):
            return int(row[k+'_vs_'+against]) if against else int(row[k])
        return dict(cohort=row['cohort'], candidate=candidate, reference=reference,
                    n=int(row['n']), disagreements=get('disagreements'),
                    harm=get('harm' if against else 'h'),
                    benefit=get('benefit' if against else 'corrections'),
                    extra_requests=get('extra_requests') if against else 0,
                    extra_switches=get('extra_switches') if against else 0)

    totals, pairs = [], []
    for r in read('fitted'):
        if r['decoder'] != 'ET':
            continue
        name = 'July_ET_'+r['channel']
        n = int(r['n'])
        assert int(r['requests']) == 2*n and int(r['handoffs']) == n
        totals.append(cost(r['cohort'], name, n, int(r['errors']), 2*n, n, n, n))
        pairs.append(contrast(r, name, 'raw_pair'))
    for r in read('within_decoder'):
        if r['decoder'] == 'ET':
            pairs.append(contrast(r, 'July_ET_'+r['candidate'], 'July_ET_'+r['reference']))

    # Each path is encoded in query order. Owners are A for M,C and B for Y,S.
    adaptive = {(r['cohort'],float(r['cap']),r['method']):r for r in read('adaptive_control')}
    for cohort in COHORTS:
        two, three, full = (adaptive[cohort,cap,'dp'] for cap in (.5,.75,1.))
        cys = adaptive[cohort,.75,'fixed_best']
        for name,r in [('adaptive_two',two),('adaptive_three',three),('fixed_CYS',cys)]:
            n, requests, n_a, switches, both = 0,0,0,0,0
            for item in r['path_counts'].split('|'):
                path, count = item.split(':')
                count = int(count)
                assert set(path) <= set('MCYS') and len(set(path)) == len(path)
                assert 'Y' not in path or ('C' in path and path.index('C') < path.index('Y'))
                owns_a = [p in 'MC' for p in path]
                n += count
                requests += len(path)*count
                n_a += sum(owns_a)*count
                switches += sum(x != y for x,y in zip(owns_a,owns_a[1:]))*count
                both += (len(set(owns_a))==2)*count
            assert (n,requests,switches)==tuple(int(r[k]) for k in ('n','requests','switches'))
            totals.append(cost(cohort,name,n,int(r['errors']),requests,n_a,switches,both))
        pairs.extend([contrast(two,'adaptive_two','message_pair','fixed_CY'),
                      contrast(three,'adaptive_three','message_pair','fixed_CY'),
                      contrast(three,'adaptive_three','fixed_CYS','fixed_best'),
                      contrast(full,'coordinated','adaptive_three','previous_prefix')])
    assert len(totals)==24 and len(pairs)==56
    return totals,pairs
