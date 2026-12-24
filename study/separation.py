"""Audit greedy root separation under three independent design distributions.

All designs are hypothetical and conditionally independent given a three-valued
class. The two-stage bound follows from the three cheapest distinct costs
summing to five, above the path cap four. Neither the Monte Carlo fractions
nor the stratified fractions are frequencies in a manufacturing population.
Run: python separation.py. Requires NumPy and pandas only.
"""
from pathlib import Path
from fractions import Fraction as F
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent / "results"
N = 200_000
SEEDS = dict(broad=81777, targeted=81778, local=81779)
P0 = np.array([25, 30, 45])
L0 = np.array([[93, 8, 8], [8, 89, 12], [12, 18, 95], [62, 58, 55]])
COST = (2, 2, 3, 1)
NAMES = ("Y", "W", "C", "D", "stop")
PRICE, EPS = F(1, 100), F(1, 10**10)
CAP = 4
assert sorted(COST)[2] + sum(sorted(COST)[:2]) > CAP >= max(COST)


def generate(name, n):
    rng = np.random.default_rng(SEEDS[name])
    if name == "local":
        p = P0 / 100 + rng.uniform(-.04, .04, (n, 3))
        p /= p.sum(axis=1, keepdims=True)
        l = L0 / 100 + rng.uniform(-.04, .04, (n, 4, 3))
    else:
        p = rng.dirichlet(np.ones(3), n)
        if name == "broad":
            l = rng.random((n, 4, 3))
        elif name == "targeted":
            # Independent entries. Each of Y,W,C specialises in one mechanism.
            a = np.eye(4, 3, dtype=bool)
            lo, hi = np.where(a, .75, .02), np.where(a, .98, .25)
            lo[3], hi[3] = .40, .65
            l = rng.uniform(lo, hi, size=(n, 4, 3))
        else:
            raise ValueError(name)
    assert np.allclose(p.sum(axis=1), 1.) and l.min() >= 0 and l.max() <= 1
    return p, l


def batch(p, l):
    """Vectorised Bellman enumeration with unnormalised class masses.

    At each child there is at most one more purchase. Store both the exact
    conditional continuation cost and the cost using the source's cutoff.
    The cutoff affects decisions only, never the fees paid.
    """
    n = len(p)
    eps = float(EPS)
    fee = np.array(COST) * float(PRICE)
    stop = p.sum(axis=1) - p.max(axis=1)
    one = np.empty((n, 5))
    opt = np.empty_like(one)
    greedy = np.empty_like(one)
    one[:, 4] = opt[:, 4] = greedy[:, 4] = stop
    for i, c in enumerate(COST):
        one[:, i] = opt[:, i] = greedy[:, i] = fee[i]
        for prob in (l[:, i], 1 - l[:, i]):
            w = p * prob
            mass = w.sum(axis=1)
            terminal = mass - w.max(axis=1)
            best = terminal.copy()
            for j, d in enumerate(COST):
                if i == j or c + d > CAP:
                    continue
                pos = w * l[:, j]
                test = mass * (1 + fee[j]) - pos.max(axis=1) - (w - pos).max(axis=1)
                best = np.minimum(best, test)
            one[:, i] += terminal
            opt[:, i] += best
            greedy[:, i] += np.where(terminal - best > eps * mass, best, terminal)
    root = np.argmin(one[:, :4], axis=1)
    ix = np.arange(n)
    root[stop - one[ix, root] <= eps] = 4
    ranks = np.sort(one, axis=1)
    # Unpenalised root score gap to the runner-up, counting stopping as 0.
    # A decision changed by epsilon has a signed non-positive margin.
    margin = np.where(one[ix, root] == ranks[:, 0], ranks[:, 1] - ranks[:, 0],
                      ranks[:, 0] - one[ix, root])
    g, v = greedy[ix, root], opt.min(axis=1)
    assert (g >= v - 1e-12).all() and (g <= stop + 1e-12).all()
    return dict(root=root, margin=margin, JG=g, V=v, regret=np.maximum(0., g-v),
                scores=stop[:, None]-one, forced=opt)


def rational(p, l):
    """Independent scalar recursion in normalised posteriors, exact rationals."""
    def children(w, i):
        for t in (l[i], tuple(1-x for x in l[i])):
            post = tuple(a*b for a, b in zip(w, t))
            m = sum(post)
            if m:
                yield m, tuple(a/m for a in post)
    def risk(w):
        return 1-max(w)
    def visit(w, avail, b, use_greedy):
        feasible = [i for i in avail if COST[i] <= b]
        def q(i, recurse):
            r = tuple(j for j in avail if j != i)
            return PRICE*COST[i]+sum(
                m * (visit(x, r, b-COST[i], use_greedy) if recurse else risk(x))
                for m, x in children(w, i))
        if not feasible:
            return risk(w)
        if use_greedy:
            cand = min((q(i, False), i) for i in feasible)
            return q(cand[1], True) if risk(w)-cand[0] > EPS else risk(w)
        return min([risk(w)] + [q(i, True) for i in feasible])
    avail = tuple(range(4))
    scores, forced = [], []
    for i in avail:
        rest = tuple(j for j in avail if j != i)
        scores.append(risk(p)-PRICE*COST[i]-sum(m*risk(x) for m,x in children(p,i)))
        forced.append(PRICE*COST[i]+sum(
            m*visit(x, rest, CAP-COST[i], False) for m,x in children(p,i)))
    scores.append(F(0))
    forced.append(risk(p))
    root = scores.index(max(scores)) if max(scores) > EPS else 4
    margin = scores[root] - max(s for j,s in enumerate(scores) if j != root)
    g = visit(p, avail, CAP, True)
    v = visit(p, avail, CAP, False)
    return dict(root=root, margin=margin, JG=g, V=v, regret=g-v, scores=scores, forced=forced)


def check(p, l, out, k):
    # Re-normalise the exact fractions representing the sampled IEEE numbers.
    w = tuple(F(float(x)) for x in p[k])
    w = tuple(x/sum(w) for x in w)
    z = tuple(tuple(F(float(v)) for v in x) for x in l[k])
    truth = rational(w, z)
    for col in truth:
        np.testing.assert_allclose(out[col][k], np.asarray(truth[col], float),
                                   rtol=0., atol=3e-14)


def report(name):
    p, l = generate(name, N)
    out = batch(p, l)
    r, margin = out['regret'], out['margin']
    sample = list(range(20)) + [r.argmax(), margin.argmin(),
                               (r*(margin>=.02)).argmax(), abs(r-.05).argmin()]
    for k in sample:
        check(p, l, out, k)
    high = (r > .05)
    masks = {
        "all": np.ones(N, bool),
        "margin_lt_005": margin < .005,
        "margin_005_to_020": (margin >= .005) & (margin < .02),
        "margin_020_to_050": (margin >= .02) & (margin < .05),
        "margin_ge_050": margin >= .05,
        "margin_ge_020": margin >= .02,
    }
    assert sum(mask.sum() for mask in list(masks.values())[1:5]) == N
    stats = []
    for tag, mask in masks.items():
        n = int(mask.sum())
        if not n:
            continue
        joint = int((high & mask).sum())
        prob = joint/N
        stats.append(dict(generator=name, seed=SEEDS[name], total=N, stratum=tag,
                          n=n, stop=int((out['root'][mask]==4).sum()),
                          mean_regret=r[mask].mean(), max_regret=r[mask].max(),
                          gt_01=int((r[mask]>.01).sum()), gt_05=joint,
                          gt_10=int((r[mask]>.10).sum()), conditional_gt_05=joint/n,
                          joint_gt_05=prob, mcse_joint_gt_05=np.sqrt(prob*(1-prob)/N),
                          rational_checks_per_generator=len(sample)))
    return stats


def examples():
    # Keep p, Y, W, D unchanged. Only two off-target probabilities of C change.
    modified = L0.copy()
    modified[2] = [5, 5, 95]
    rows = []
    for tag, l in (("original", L0), ("separated", modified)):
        v = rational(tuple(F(int(x), 100) for x in P0),
                     tuple(tuple(F(int(x), 100) for x in a) for a in l))
        test = batch(P0[None]/100, l[None]/100)
        for col in v:
            np.testing.assert_allclose(test[col][0], np.asarray(v[col], float),
                                       rtol=0., atol=3e-14)
        assert v["root"] == 2 and v["forced"][2] == v["JG"] and v["forced"][1] == v["V"]
        assert v["V"] == F(18796, 100000)
        assert v["regret"] == F(16854 if tag=="original" else 12954,100000)
        # Couple the latent class and at most two purchased outcomes. Even
        # conditional on a common history, the next match fails with probability
        # at most delta under within-class conditional independence.
        radius, delta = (F(4,1000), F(5,1000)) if tag=="separated" else (F(0),F(0))
        min_gap = v["margin"] - 2*(radius+delta)
        lower = v["forced"][2] - v["V"] - 2*(1+CAP*PRICE)*(radius+2*delta)
        assert min_gap > EPS
        if tag=="separated":
            assert min_gap == F(215,10000) and lower == F(10042,100000)
        for j, action in enumerate(NAMES):
            entries = l[j]/100 if j<4 else [""]*3
            rows.append(dict(case=tag, action=action, l_F=entries[0], l_M=entries[1],
                        l_I=entries[2], score=float(v["scores"][j]), Q=float(v["forced"][j]),
                        score_fraction=str(v["scores"][j]), Q_fraction=str(v["forced"][j]),
                        greedy_root=NAMES[v["root"]], gap=float(v["margin"]),
                        JG=float(v["JG"]), V=float(v["V"]), regret=float(v["regret"]),
                        radius_TV=float(radius), max_entry_change=float(delta),
                        margin_lower=float(min_gap), regret_lower=float(lower)))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    witnesses = examples()
    witnesses.to_csv(OUT/'separation_examples.csv', index=False)
    print(witnesses.to_string(index=False), flush=True)
    df = pd.DataFrame([row for name in SEEDS for row in report(name)])
    df.to_csv(OUT/'separation.csv', index=False)
    print(df.to_string(index=False))
