"""Average sample numbers for a fixed disagreement audit with harm curtailment.

Python 3.10+ standard library. Run python curtailment.py from study/, or pass
the aggregate results directory as the sole argument. All comparisons,
probabilities, and means are rational until CSV display. No row data are read.
"""
from csv import DictReader, DictWriter
from fractions import Fraction as F
from math import ceil, comb
from pathlib import Path
import sys


def plans(C, M, q, K, c):
    """Fixed interim level 1/60. Build split bounds and joint integer cutoffs."""
    cutoff = C[M][q] // 60
    upper = [0] * (q + 1)
    a = q if K > M else -1
    for d in range(M + 1):
        mass = 0
        for x in range(max(0, q + d - M), min(q, d) + 1):
            mass += C[d][x] * C[M-d][q-x]
            if d == K and mass > cutoff and a < 0:
                a = x - 1
            if mass > cutoff // 2:
                upper[x] = d
                if d != K or mass > cutoff:
                    break
    # Inversion of one-sided hypergeometric tails (probability > 1/120).
    for x in range(1, q+1):
        upper[x] = max(upper[x-1], upper[x])
    # A boundary population with minimum neutral count.
    w = (M-c) % 2
    h, b = (M-w+c)//2, (M-w-c)//2
    assert -M <= c <= M
    counts = [0] * (2*q + 1)
    for z in range(w+1):
        for x in range(max(0,q-z-b),min(h,q-z)+1):
            counts[2*x+z] += C[h][x] * C[b][q-z-x]
    assert sum(counts) == C[M][q]
    total, t = 0, -q-1
    for n in counts:
        if total+n > cutoff:
            break
        total += n
        t += 1

    def point(h, b, w, sample, score):
        lo = max(0, score, (sample+score-w+1)//2)
        hi = min(h, b+score, (sample+score)//2)
        return sum(C[h][x]*C[b][x-score]*C[w][sample-2*x+score] for x in range(lo,hi+1))

    # Visit every population on the boundary h-b=c, keeping the tightest cutoff.
    while h and b:
        h -= 1
        b -= 1
        total += point(h,b,w,q-1,t) - point(h,b,w,q-1,t+1)
        w += 2
        while total > cutoff:
            total -= point(h,b,w,q,t)
            t -= 1
    return {'joint_test': lambda x,y: x <= a and x-y <= t,
            'old_split_bounds': lambda x,y: upper[x] < K and upper[x]+upper[q-y]-M < c}


def audit(C, M, h, b, K, looks):
    """Count surviving words in harms, corrections and neutral disagreements."""
    w = M-h-b
    paths = C[M][h] * C[M-h][w]
    # The Kth harm in a uniformly random ordering, capped at M when absent.
    mean_rank = F(K*(M+1),h+1) if h >= K else F(M)
    if h >= K:
        mass = sum(r*comb(r-1,K-1)*comb(M-r,h-K) for r in range(K,M-h+K+1))
        assert F(mass,comb(M,h)) == mean_rank
    passing = 0
    ordinary, curtailed = F(M), mean_rank
    # An earlier pass is impossible after reaching K, so discard those prefixes.
    rows = min(K,h+1)
    live = [[0]*(w+1) for _ in range(rows)]
    live[0][0] = 1
    for q in range(1,max(looks)+1):
        # Descending updates retain the previous-layer counts of both neighbours.
        for x in range(min(rows-1,q),-1,-1):
            row = live[x]
            for z in range(min(q-x,w),-1,-1):
                y = q-x-z
                row[z] = ((row[z] if 0 < y <= b else 0)
                          + (live[x-1][z] if x and y <= b else 0)
                          + (row[z-1] if z and y <= b else 0))
        if q not in looks:
            continue
        for x, row in enumerate(live):
            first = 0
            for z,n in enumerate(row):
                if n and looks[q](x,q-x-z):
                    first += n*C[M-q][h-x]*C[M-q-h+x][w-z]
                    row[z] = 0
            if first:
                passing += first
                p = F(first, paths)
                ordinary -= p*(M-q)
                # Given this prefix, the unseen suffix is uniformly ordered.
                extra = F((K-x)*(M-q+1),h-x+1) if h >= K else M-q
                curtailed -= p*extra
    early = F(passing,paths)
    assert 0 <= early <= 1 and 0 <= curtailed <= ordinary <= M
    assert mean_rank-M*early <= curtailed <= mean_rank
    if h < K:
        assert ordinary == curtailed
    return early,ordinary,mean_rank,curtailed


def run(root):
    def read(name):
        with (root/(name+'.csv')).open(newline='',encoding='utf-8') as f:
            return list(DictReader(f))
    prior = {(r['reference'],r['method']):r for r in read('audit_joint_schedule')}
    out = []
    C = [[1]]
    for r in read('paired_audit'):
        ref = r['reference']
        if r['candidate']!='A1' or ref not in ('G1','L0','P0'):
            continue
        N,M,h,b = (int(r[k]) for k in ('n','m','harm','benefit'))
        K = N//50 + 1
        units = F(r['cost_term'])*N*40
        assert abs(units-round(units)) < F(1,10**8)
        c = ceil(F(-round(units),40))
        while len(C) <= M:
            v = C[-1]
            C.append([1]+[x+y for x,y in zip(v,v[1:])]+[1])
        rules = {q:plans(C,M,q,K,c) for q in [ceil(F(M,k)) for k in (10,4,2)]}
        for method in ('joint_test','old_split_bounds'):
            e,a,rk,s = audit(C,M,h,b,K,{q:pair[method] for q,pair in rules.items()})
            old = prior[ref,method]
            assert abs(float(e)-float(old['prob_pass_before_census'])) < 1e-12
            assert abs(float(a)-float(old['expected_labels'])) < 1e-9
            out.append(dict(reference=ref,method=method,M=M,h=h,K=K,
                            early_pass=float(e),asn_original=float(a),
                            mean_rank_or_census=float(rk),asn_curtailed=float(s),
                            reduction_percent=float(100*(a-s)/a)))
    assert len(out) == 6
    with (root/'curtailment.csv').open('w',newline='',encoding='utf-8') as f:
        writer=DictWriter(f,fieldnames=out[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)


if __name__ == '__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'results')
