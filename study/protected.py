"""Independent, full-law verification of protected replacement in Table 1.

Run python protected.py. One joint law gives the common potential outcomes
of both frozen policies. Separate suprema for harm and priced loss can use
different extremisers. Probabilities are unconditional over the three classes.

For G0, harm is impossible in F, requires W- in M, and requires W+ or Y+
in I. The corresponding bounds are attainable simultaneously. Conditional
on M use a uniform latent coordinate and nest W- of length .11+d inside
C- of length .82. Conditional on I place disjoint W+ and Y+ intervals of
lengths .12+d and .08+d inside C+ of length .95. Remaining coordinates can
have nominal independent distributions. These inclusions hold on [0,.258].
Thus the linear formula is valid throughout the interval, independently
of the floating point LP grid. Fixed WY has the same labels as T.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv
import numpy as np
from scipy.optimize import linprog

OUT = Path(__file__).resolve().parent / "results"
PRIOR = (25, 30, 45)
# One row per class F,M,I. Columns Y,W,C,D. Units are hundredths.
SIGNALS = ((93, 8, 12, 62), (8, 89, 18, 58), (8, 12, 95, 55))
P = np.array(PRIOR) / 100
L = np.array(SIGNALS) / 100
STATES = list(product(range(3), range(2), range(2), range(2), range(2)))
H, Y, W, C, D = np.array(STATES).T
T = np.where(W, 1, np.where(Y, 0, 2))
TC = np.where(W, 2, 4)
G0 = np.where(C, 2, 1)
# Fixed comparator labels for (W,Y) = 00,01,10,11.
WY = np.array([2, 0, 1, 1])[2*W + Y]
assert np.array_equal(T, WY)
EQ = (H[None, :] == np.arange(3)[:, None]).astype(float)
TEST = np.vstack([np.array([Y,W,C,D])*row for row in EQ])
UB = np.vstack([TEST, -TEST])
LIMIT, LAST = F(15,100), F(258,1000)
CUTOFF = (LIMIT-F(123,1000))/F(6,5)
A = F(8141,47100)
CROSS = F(877,12450)


def exact_harm(d):
    assert 0 <= d <= LAST
    # Sufficient conditions for the two nested-interval constructions above.
    assert F(11,100)+d <= F(82,100)
    assert F(20,100)+2*d <= F(95,100)
    harm = F(30,100)*(F(11,100)+d)+F(45,100)*(F(20,100)+2*d)
    assert harm == F(123,1000)+F(6,5)*d
    return harm


def nominal():
    # Conditional independence at Table 1 is used only for this reference.
    masses = []
    for h, *bits in STATES:
        mass = F(PRIOR[h], 100)
        for q, x in zip(SIGNALS[h], bits):
            mass *= F(q if x else 100-q, 100)
        masses.append(mass)
    assert sum(masses) == 1
    def avg(v):
        return sum(m * int(a) for m, a in zip(masses,v))
    j = avg(T != H) + avg(TC)/100
    g = avg(G0 != H) + F(3,100)
    w = avg(WY != H) + F(4,100)
    h = avg((T != H) & (G0 == H))
    assert (j, g, w) == (F(18796,100000), F(3565,10000), F(19478,100000))
    assert g-j == F(16854,100000) and w-j == F(682,100000)
    assert h == F(108456,10**6)
    return dict(nominal_JT=float(j), nominal_JG0=float(g), nominal_JWY=float(w),
                nominal_advantage_G0=float(g-j), nominal_advantage_WY=float(w-j),
                nominal_harm_G0=float(h), nominal_harm_WY=0.)


def solve(d, payoff):
    """48 joint masses, 3 class totals, upper and lower bounds for 12 marginals."""
    hi = P[:,None] * np.minimum(1., L+float(d))
    lo = P[:,None] * np.maximum(0., L-float(d))
    bounds = np.r_[hi.ravel(), -lo.ravel()]
    r = linprog(-payoff, A_ub=UB, b_ub=bounds, A_eq=EQ, b_eq=P,
                bounds=(0, None), method='highs')
    if not r.success:
        raise ArithmeticError(r.message)
    u, v = -r.ineqlin.marginals, -r.eqlin.marginals
    err = max(np.abs(EQ @ r.x-P).max(), (UB @ r.x-bounds).max(), -r.x.min(),
              -u.min(), (payoff-UB.T @ u-EQ.T @ v).max(),
              abs(bounds @ u + P @ v + r.fun))
    assert err < 1e-9
    return -r.fun, err


def audit(d, nom):
    target = exact_harm(d)
    row = dict(delta=float(d), delta_exact=str(d), harm_G0_exact=str(target),
               harm_G0_formula=float(target), limit=float(LIMIT),
               protected_G0=int(target<=LIMIT), protected_WY=1)
    assert (target <= LIMIT) == (d <= CUTOFF)
    residuals = []
    for label, ref, cost in [('G0',G0,3), ('WY',WY,4)]:
        harm = ((T != H) & (ref == H)).astype(float)
        loss = (T != H).astype(float)-(ref != H).astype(float)+.01*(TC-cost)
        top, e = solve(d, harm)
        diff, f = solve(d, loss)
        residuals.extend([e,f])
        assert abs(top - float(target if label=='G0' else 0)) < 1e-9
        if label == 'WY':
            expected = -F(2,100)*sum(F(p,100)*max(0,F(s[1],100)-d)
                                    for p,s in zip(PRIOR,SIGNALS))
            assert abs(diff-float(expected)) < 1e-9
        elif d <= A:
            expected = -F(16282,100000) + F(1992,1000)*d + F(45,100)*min(d,F(5,100))
            assert abs(diff-float(expected)) < 1e-9
            assert (expected < 0) == (d<CROSS)
        row['harm_'+label+'_LP'] = round(float(top), 12) + 0.0
        row['upper_JT_minus_J'+label] = round(float(diff), 12) + 0.0
    return {**row, **nom, 'max_primal_dual_residual':float(max(residuals))}


def main():
    assert CUTOFF == F(225,10000)
    nom = nominal()
    widths = {F(i,1000) for i in range(259)} | {
        CUTOFF-F(1,100000), CUTOFF, CUTOFF+F(1,100000), CROSS, A}
    rows = [audit(d, nom) for d in sorted(widths)]
    OUT.mkdir(exist_ok=True)
    with (OUT/'protected.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(nom)
    print('Widths:',len(rows),'LPs:',4*len(rows),
          'max residual:',max(r['max_primal_dual_residual'] for r in rows))
    for r in rows:
        if r['delta'] in (0., .02249, .0225, .02251, .05, float(CROSS), .1, .258):
            print({k:v for k,v in r.items() if not k.startswith('nominal')})


if __name__ == '__main__':
    main()
