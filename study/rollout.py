"""One policy-improvement sweep for nominal TEX-KNOW, with exact branch sums.

Model: three classes with prior (.25,.30,.45), single-use binary tests,
independent conditional on class. For each of 16 seeds, costs are iid uniform
on {1,2,3} and class-conditional positive probabilities are iid U[.05,.95],
independently of costs. Prefixes give the five test-menu sizes for that seed.
Misclassification costs one, the price per credit is .01 and the path cap is 4.
No observations are sampled. Values integrate the complete executed tree.
The seeds sample designed models, not empirical classes or production batches.

Proof under the stated model, at any fixed prior. Let G evaluate the entire
recursive greedy policy, and let Q_G(s,a) take a feasible action a and then
follow G, with stop allowed. The minimum over a is at most Q_G(s,G(s))=G(s).
This proves root-only rollout does no worse than G. Define R to pick that
same argmin at each reached state. By induction on the remaining budget,
R's child values are no larger than G's. Substituting these into the selected
action shows V_R(s) <= min_a Q_G(s,a) <= G(s), since branch masses are
nonnegative. The base case has only stop. Thus DP <= R <= root-only <= G
in objective, not necessarily in error or spend separately. The comparison
is nominal, not a guarantee under misspecification. At depth D, at most
2**D-1 decision nodes each compare up to n continuations by a greedy tree
of at most 2**D nodes, with O(k*n) work per greedy decision. The bound is
O(k*n**2*4**D) for one improved tree, still exponential in allowed depth.

Run with Python and NumPy. CSV timing columns are wall-clock diagnostics.
"""
from pathlib import Path
from statistics import mean, median
from time import perf_counter
from typing import NamedTuple
import csv
import numpy as np

OUT = Path(__file__).resolve().parent / "results"
SIZES = (8, 16, 32, 64, 128)
SEEDS = range(241226, 241242)
PRIOR = np.array([.25, .30, .45])
PRICE = .01
CAP = 4
EPSILON = 1e-10
TOL = 1e-12


class Result(NamedTuple):
    objective: float  # Objective, error and spend include the probability of reaching this state.
    error: float
    spend: float
    max_spend: int    # Path maximum from this node, without probability weighting.
    action: int       # Zero-based test, -1 for stop.


def solve(cost, likelihood, mode):
    """Cold start for each comparator. Pos/neg bit masks identify assignments."""
    n = len(cost)
    ids = tuple(range(n))
    bits = tuple(1 << i for i in ids)
    complement = 1-likelihood
    fees = PRICE*cost
    costlist = cost.tolist()
    candidate = {b: tuple(i for i in ids if costlist[i] <= b) for b in range(CAP+1)}
    evaluations = {"greedy": 0, "root": 0, "sweep": 0, "dp": 0, "tested": 0}
    cache = {}

    def visit(policy, pos, neg, b, w):
        # The same assignment obtained in another order has the same posterior.
        key = (policy, pos, neg)
        if key in cache:
            return cache[key]
        evaluations[policy] += 1
        used = pos | neg
        mass = float(w.sum())
        error = mass - float(w.max())
        best = Result(error, error, 0., 0, -1)
        available = [i for i in candidate[b] if not used & bits[i]]
        if available and policy == "greedy":
            # Compare expected MAP accuracy gains, using unnormalised masses.
            plus = likelihood * w
            score = plus.max(axis=1) + (w-plus).max(axis=1) - w.max() - mass*fees
            i = available[int(np.argmax(score[available]))]
            available = [i] if score[i] > mass*EPSILON else []
        # For root/sweep, evaluate every first action against GREEDY, not R.
        base = "dp" if policy == "dp" else "greedy"

        def buy(i, continuation):
            evaluations["tested"] += 1
            c = costlist[i]
            assert c <= b and not bits[i] & used
            a = visit(continuation, pos|bits[i], neg, b-c, w*likelihood[i])
            d = visit(continuation, pos, neg|bits[i], b-c, w*complement[i])
            err = a.error + d.error
            spend = mass*c + a.spend + d.spend
            return Result(err + PRICE*spend, err, spend, c+max(a.max_spend, d.max_spend), i)

        for i in available:
            choice = buy(i, base)
            if policy == "greedy" or choice.objective < best.objective:
                best = choice
        if policy == "sweep" and best.action >= 0:
            improved = buy(best.action, "sweep")
            assert improved.objective <= best.objective + TOL
            best = improved
        cache[key] = best
        return best

    result = visit(mode, 0, 0, CAP, PRIOR)
    assert 0 <= result.spend <= result.max_spend + TOL and result.max_spend <= CAP
    assert abs(result.error + PRICE*result.spend - result.objective) < TOL
    assert -TOL <= result.error <= 1+TOL
    counts = (len(cache), evaluations["tested"])
    cache.clear()
    return result, counts


def run(n, seed):
    rng = np.random.default_rng(seed)
    cost = rng.integers(1, 4, size=max(SIZES))[:n]
    likelihood = rng.uniform(.05, .95, size=(max(SIZES), 3))[:n]
    row = dict(n=n, seed=seed, cap=CAP, price=PRICE,
               count_c1=int(sum(cost==1)), count_c2=int(sum(cost==2)), count_c3=int(sum(cost==3)))
    for mode in ("greedy", "root", "sweep", "dp"):
        if mode == "dp" and n > 32:
            continue
        t = perf_counter()
        result, (states, branches) = solve(cost, likelihood, mode)
        row[mode+"_seconds"] = perf_counter()-t
        row.update({mode+"_"+k:v for k,v in result._asdict().items()})
        row[mode+"_states"] = states
        row[mode+"_purchases_evaluated"] = branches
    assert row["sweep_objective"] <= row["root_objective"]+TOL
    assert row["root_objective"] <= row["greedy_objective"]+TOL
    if n <= 32:
        assert row["dp_objective"] <= row["sweep_objective"]+TOL
    return row


def summary(n, rows):
    out = {"n": n, "count": len(rows)}
    for mode in ("greedy", "root", "sweep", "dp"):
        if mode+"_objective" not in rows[0]:
            continue
        for field in ("objective", "error", "spend", "states", "purchases_evaluated"):
            out[mode+"_mean_"+field] = mean(r[mode+"_"+field] for r in rows)
        out[mode+"_max_path"] = max(r[mode+"_max_spend"] for r in rows)
        out[mode+"_median_seconds"] = median(r[mode+"_seconds"] for r in rows)
    for x, y in (("greedy","root"), ("greedy","sweep"), ("root","sweep"),
                 ("greedy","dp"), ("root","dp"), ("sweep","dp")):
        if y+"_objective" in rows[0]:
            diff = [r[x+"_objective"] - r[y+"_objective"] for r in rows]
            name = x+"_minus_"+y
            out[name+"_mean"] = mean(diff)
            out[name+"_max"] = max(diff)
            out[name+"_strict"] = sum(d > TOL for d in diff)
    return out


def write_csv(name, rows):
    with (OUT/name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUT.mkdir(exist_ok=True)
    records, summaries = [], []
    for n in SIZES:
        rows = [run(n, seed) for seed in SEEDS]
        records.extend(rows)
        s = summary(n, rows)
        summaries.append(s)
        print(n, [(m, s.get(m+"_mean_objective")) for m in ("greedy","root","sweep","dp")],
              "sweep improves", s["greedy_minus_sweep_strict"], "of", len(rows), flush=True)
    write_csv("rollout.csv", records)
    write_csv("rollout_summary.csv", summaries)


if __name__ == "__main__":
    main()
