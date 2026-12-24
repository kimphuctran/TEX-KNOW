"""Finite-log audit for a frozen candidate and incumbent under zero-one loss.

Both predictions and both normalised costs must be known on every row.
Only audited disagreement labels enter the release decision. Complete labels
are used separately for retrospective diagnostics. Coverage is over the
random audit draw on this log, not over future observations or new policies.
Run this module directly for independent small-population coverage checks.
"""
from fractions import Fraction
from math import comb
import numpy as np


def _upper(m, q, x, tail):
    """Largest feasible count d with Pr[Hypergeom(m,d,q) <= x] > tail.

    Exact integer comparisons, including equality at the rejection threshold.
    The two bounds of the search also handle a census or an empty audit.
    """
    left, right = x, m - q + x
    if left == right or x == q:
        return right
    threshold = comb(m, q) * tail.numerator // tail.denominator
    while left < right:
        d = (left + right + 1) // 2
        # Sum the lower tail backwards from x, using integral multiplicities.
        term = comb(d, x) * comb(m - d, q - x)
        count = term
        j = x
        while j > max(0, q + d - m) and count <= threshold:
            term = term * j * (m - d - q + j) // ((d - j + 1) * (q - j + 1))
            count += term
            j -= 1
        if count > threshold:
            left = d
        else:
            right = d - 1
    return left


def audit(y, a, r, ca, cr, price=0.1, frac=0.25, alpha=0.05, tau=0.02, seed=241226):
    """Compare candidate a with reference r on one fixed, nonempty log.

    y, a, r are equal-length vectors of integer class indices. ca and cr
    are nonnegative per-row acquisition costs, or constants. The known
    acquisition-cost difference excludes manual labelling costs. A harm
    is an incorrect candidate with a correct incumbent. A benefit is the
    reverse. A multiclass disagreement can be wrong for both.

    Preselect the policy pair, fraction and tolerance before sampling.
    Reusing the sample to search over policies needs simultaneous control.
    """
    y, a, r = (np.asarray(z) for z in (y, a, r))
    if (y.ndim != 1 or y.size == 0 or a.shape != y.shape or r.shape != y.shape
            or any(z.dtype.kind not in 'iub' for z in (y, a, r))):
        raise ValueError('Expected nonempty aligned integer label and prediction vectors')
    n = len(y)
    ca, cr = (np.broadcast_to(np.asarray(c, dtype=float), (n,)) for c in (ca, cr))
    if any(not np.isfinite(c).all() or (c < 0).any() for c in (ca, cr)):
        raise ValueError('Costs must be finite and nonnegative')
    if not (0 <= frac <= 1 and 0 < alpha < 1 and 0 <= tau <= 1
            and np.isfinite(price) and price >= 0):
        raise ValueError('Invalid audit fraction, error level, tolerance or price')

    disagreements = np.flatnonzero(a != r)
    m = len(disagreements)
    fraction = Fraction(str(frac))
    q = (fraction.numerator * m + fraction.denominator - 1) // fraction.denominator
    selected = np.random.default_rng(seed).choice(disagreements, size=q, replace=False)
    # On a disagreement only one prediction can be correct.
    sample_harm = int(np.count_nonzero(r[selected] == y[selected]))
    sample_benefit = int(np.count_nonzero(a[selected] == y[selected]))
    tail = Fraction(str(alpha)) / 2
    upper_harm = _upper(m, q, sample_harm, tail)
    lower_benefit = m - _upper(m, q, q - sample_benefit, tail)
    cost_term = float(price * np.mean(ca - cr))
    upper_gap = (upper_harm - lower_benefit) / n + cost_term
    eligible = bool(upper_gap < 0 and upper_harm / n <= tau)

    # These full-log quantities never participate in the decision.
    harm = int(np.count_nonzero((a != y) & (r == y)))
    benefit = int(np.count_nonzero((a == y) & (r != y)))
    gap = (harm - benefit) / n + cost_term
    return dict(n=n, m=m, q=q, harm=harm, benefit=benefit,
                sample_harm=sample_harm, sample_benefit=sample_benefit,
                upper_harm=upper_harm, lower_benefit=lower_benefit,
                cost_term=cost_term, gap=gap, upper_gap=upper_gap,
                upper_harm_rate=upper_harm/n, eligible=eligible,
                covered=bool(harm <= upper_harm and benefit >= lower_benefit))


def checks():
    """Enumerate the joint audit distribution independently of inversion."""
    from scipy.stats import hypergeom
    levels = (Fraction(1, 20), Fraction(1, 5))
    cases, worst = 0, Fraction(0)
    for alpha in levels:
        for m in range(13):
            for q in range(m + 1):
                u = [_upper(m, q, x, alpha / 2) for x in range(q + 1)]
                low = [m - u[q-x] for x in range(q + 1)]
                if m:
                    # Independent inversion, allowing scipy roundoff at ties.
                    d = np.arange(m + 1)
                    for x in range(q + 1):
                        keep = hypergeom.cdf(x, m, d, q) > float(alpha)/2 + 1e-12
                        assert u[x] == int(d[keep].max())
                for h in range(m + 1):
                    for b in range(m - h + 1):
                        both_wrong = m - h - b
                        bad = total = 0
                        for x in range(min(q, h)+1):
                            for z in range(min(q - x, b)+1):
                                weight = comb(h, x) * comb(b, z) * comb(both_wrong, q-x-z)
                                total += weight
                                if u[x] < h or low[z] > b:
                                    bad += weight
                        assert total == comb(m, q)
                        assert Fraction(bad, total) <= alpha
                        if alpha == levels[0]:
                            worst = max(worst, Fraction(bad, total))
                        cases += 1
    assert _upper(40, 1, 0, Fraction(1, 40)) == 38  # equality rejects
    same = audit([0, 1], [1, 1], [1, 1], 0.25, 1)
    assert same['eligible'] and same['m'] == same['q'] == same['upper_harm'] == 0
    assert not audit([0], [1], [1], 0, 0)['eligible']  # strict gain required
    y = np.array([0, 1, 2, 0, 2, 0, 0])
    a = np.array([0, 2, 0, 0, 2, 0, 0])
    r = np.array([1, 1, 1, 0, 1, 2, 1])
    ca = np.linspace(0, 1, len(a))
    full = audit(y, a, r, ca, 1, frac=1)
    assert full['m'] == full['q'] == 6
    assert full['upper_harm'] == full['harm'] == 1
    assert full['lower_benefit'] == full['benefit'] == 4
    assert full['upper_gap'] == full['gap'] < 0 and not full['eligible']
    assert audit(y, a, r, ca, 1, frac=1, tau=1/7)['eligible']
    empty = audit(y, a, r, ca, 1, frac=0)
    assert empty['upper_harm'] == 6 and empty['lower_benefit'] == 0
    partial = audit(y, a, r, ca, 1)
    assert partial['q'] == 2
    audited = np.random.default_rng(241226).choice(np.flatnonzero(a != r), 2, replace=False)
    changed = r.copy()
    changed[audited] = y[audited]
    altered = audit(changed, a, r, ca, 1)
    for field in ('eligible', 'upper_gap', 'upper_harm', 'lower_benefit'):
        assert partial[field] == altered[field]
    assert partial['gap'] != altered['gap']
    print('Joint finite-population cases:', cases,
          '| maximum noncoverage at alpha=0.05:', float(worst))


if __name__ == '__main__':
    checks()
