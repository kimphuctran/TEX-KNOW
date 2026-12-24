"""Non-uniform sensitivity audit of the original TEX-KNOW prior simplex.

Run with Python 3. No external packages required. Input is the original rational
partition for B=4, price=1/100 and greedy cutoff=1e-10. The weights on priors
are hypothetical sensitivity measures, not estimated operating frequencies.

On each of the 44 convex cells, regret is affine. Clip in rational arithmetic
to retain regret strictly greater than t, then triangulate. A flat cell equal
to t is discarded. Other boundaries have zero Dirichlet probability. In the
projection (p_F, p_M) the density is (s-1)! / prod_i (alpha_i-1)! times
prod_i p_i**(alpha_i-1), with s=sum(alpha). Use the triangle coordinates
(1-u)(1-v) A + (1-u)v B + u C on [0,1]^2. The absolute Jacobian is
(1-u)*abs(det(B-A,C-A)) in that projection. The integrand for mean regret
has degree at most s-1 in u and s-2 in v. Thus ceil(s/2) Gauss-Legendre
nodes per axis integrate these polynomials exactly in exact arithmetic.
Use decimal arithmetic at 40 digits, repeat with 8 more nodes per axis and
compare with the original uniform exact results and the mass of one.
"""
import csv
import json
import math
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "original/study/results/regions.json"
DEST = HERE / "results"
ALPHAS = ((1, 1, 1), (2, 2, 2), (5, 6, 9), (25, 30, 45),
          (9, 3, 2), (2, 2, 12))
THRESHOLDS = tuple(F(i, 100) for i in (0, 1, 5, 10, 15))
FIELDS = ("mass", "mean", "gt0", "gt01", "gt05", "gt10", "gt15")
# Original audit, original/study/results/geometry.csv, first row.
UNIFORM = tuple(map(D, ("1", "0.004778040266447904", "0.21883831542810026",
                        "0.12221651739640835", "0.027839844650955268",
                        "0.010354586787355954", "0.0015928451068387944")))


def dec(r):
    return D(r.numerator) / D(r.denominator)


def clip(poly, t):
    """Vertices are (F, M, I, regret) with exact rational entries."""
    if max(p[3] for p in poly) <= t:
        return []
    out = []
    for a, b in zip(poly[-1:] + poly[:-1], poly):
        if (a[3] - t) * (b[3] - t) < 0:
            s = (t - a[3]) / (b[3] - a[3])
            out.append(tuple(x + s*(y - x) for x, y in zip(a, b)))
        if b[3] >= t:
            out.append(b)
    return out


def triangles(poly):
    if not poly:
        return
    a = poly[0]
    for b, c in zip(poly[1:-1], poly[2:]):
        det = abs((b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]))
        if det:
            yield dec(det), tuple(map(dec, a)), tuple(map(dec, b)), tuple(map(dec, c))


def partition():
    regions = json.loads(SOURCE.read_text())
    assert len(regions) == 44
    blocks = [[] for _ in range(1+len(THRESHOLDS))]
    for region in regions:
        r = tuple(map(F, region["regret"]))
        poly = []
        for vertex in region["poly"]:
            p = tuple(map(F, vertex))
            y = sum(x*w for x, w in zip(p, r))
            assert sum(p) == 1 and min(p) >= 0 and y >= 0
            poly.append(p + (y,))
        blocks[0].extend(triangles(poly))
        for block, t in zip(blocks[1:], THRESHOLDS):
            block.extend(triangles(clip(poly, t)))
    return blocks


@lru_cache(None)
def rule(n):
    """Gauss-Legendre nodes and weights mapped from [-1,1] to [0,1]."""
    with localcontext() as ctx:
        ctx.prec = 50
        out = []
        for i in range(1, n+1):
            z = D(math.cos(math.pi * (i - 0.25)/(n + 0.5)))
            for _ in range(12):
                prev, cur = D(1), z
                for j in range(2, n+1):
                    prev, cur = cur, ((2*j-1)*z*cur - (j-1)*prev)/j
                derivative = n*(prev-z*cur)/(1-z*z)
                step = cur / derivative
                if abs(step) < D('1e-46'):
                    break
                z -= step
            else:
                raise ArithmeticError("Gauss-Legendre iteration did not converge")
            out.append(((1+z)/2, 1/((1-z*z)*derivative**2)))
        assert abs(sum(w for _, w in out)-1) < D("1e-43")
        return out


def integrate(blocks, alpha, n):
    i, j, k = (a-1 for a in alpha)
    norm = D(math.factorial(sum(alpha)-1) //
             math.prod(math.factorial(a-1) for a in alpha))
    nodes = rule(n)
    out = []
    mean = D(0)
    for idx, block in enumerate(blocks):
        mass = D(0)
        for det, a, b, c in block:
            for u, wu in nodes:
                weight = norm * det * (1-u) * wu
                x, y, z, r = ((1-u)*p + u*q for p, q in zip(a, c))
                dx, dy, dz, dr = ((1-u)*(q-p) for p, q in zip(a, b))
                for v, wv in nodes:
                    value = weight*wv*(x+dx*v)**i*(y+dy*v)**j*(z+dz*v)**k
                    mass += value
                    if idx == 0:
                        mean += value*(r + dr*v)
        out.append(mass)
    out.insert(1, mean)
    return out


def main():
    DEST.mkdir(exist_ok=True)
    with localcontext() as ctx:
        ctx.prec = 40
        blocks = partition()
        rows, checks = [], []
        for alpha in ALPHAS:
            n = (sum(alpha)+1)//2
            base = integrate(blocks, alpha, n)
            check = integrate(blocks, alpha, n+8)
            diff = max(abs(a-b) for a, b in zip(base, check))
            mass_diff = max(abs(base[0]-1), abs(check[0]-1))
            assert mass_diff < D("1e-32") and diff < D("1e-32")
            assert all(a >= b >= 0 for a,b in zip(base[2:], base[3:]))
            uniform_diff = ""
            if alpha == (1,1,1):
                uniform_diff = max(abs(a-b) for a,b in zip(base, UNIFORM))
                assert uniform_diff < D("5e-17")
            rows.append((*alpha, *base))
            checks.append((*alpha, n, n+8, mass_diff, diff, uniform_diff, *check))
            print(alpha, [float(x) for x in base], "max discrepancy", diff, flush=True)
    alpha_fields = ("alpha_F", "alpha_M", "alpha_I")
    for suffix, fields, values in [
        ("", FIELDS, rows),
        ("_checks", ("order", "check_order", "max_mass_error",
                     "max_order_difference", "uniform_reference_error",
                     *("check_" + key for key in FIELDS)), checks)
    ]:
        with (DEST/f"dirichlet{suffix}.csv").open("w", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(alpha_fields + fields)
            writer.writerows(values)


if __name__ == "__main__":
    main()
