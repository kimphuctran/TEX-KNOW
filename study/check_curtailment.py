"""Optional regression tests for curtailment.py in the study/ directory.

This test imports the original joint and split tests (NumPy required).
The production curtailment calculation itself uses the standard library only.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

from audit_joint import rules
from curtailment import audit, plans


def test_thresholds(C, M, q, K, c):
    compiled = plans(C, M, q, K, c)
    original, _ = rules(M, q, K, c, F(1,60))
    checks = 0
    for x in range(q+1):
        for y in range(q+1-x):
            for method in compiled:
                assert compiled[method](x,y) == original[method](x,y)
                checks += 1
    return checks


def test_words(C, M, K):
    # Artificial early-pass criteria ensure nontrivial early stops even at very
    # small population sizes and preserve the impossibility of passing once x>=K.
    looks = {1: lambda x,y: x<K and y>=1, M-1: lambda x,y: x<K and x-y<=0}
    totals = defaultdict(Counter)
    n = 0
    for word in product('hbn',repeat=M):
        h,b = word.count('h'),word.count('b')
        stop = rank = M
        for q in range(1,M+1):
            x,y = word[:q].count('h'),word[:q].count('b')
            if x>=K:
                rank = min(rank,q)
            if q in looks and looks[q](x,y):
                stop = min(stop,q)
        totals[h,b].update({'e':int(stop<M),'o':stop,'r':rank,
                            's':min(stop,rank),'n':1})
        n += 1
    for (h,b),row in totals.items():
        exact = tuple(F(row[k],row['n']) for k in ('e','o','r','s'))
        assert audit(C,M,h,b,K,looks)==exact
    return n


if __name__ == '__main__':
    C = [[1]]
    while len(C)<=1074:
        v = C[-1]
        C.append([1]+[x+y for x,y in zip(v,v[1:])]+[1])
    small = sum(test_thresholds(C,M,q,K,c) for M in range(1,10) for q in range(1,M+1)
                for K in range(1,M+2) for c in range(-M,M+1))
    actual = sum(test_thresholds(C,M,q,87,c) for M,c in [(1074,-125),(219,17),(90,17)]
                 for q in ((M+9)//10,(M+3)//4,(M+1)//2))
    seq = sum(test_words(C,M,K) for M in range(2,9) for K in range(1,M+2))
    assert (small,actual,seq)==(188760,394190,83646)
    print(f'{small} small and {actual} study decision cells. {seq} ordering-threshold pairs.')
