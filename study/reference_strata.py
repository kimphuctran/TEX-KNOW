"""Reproduce the fixed-candidate subgroup analysis in the August knitting log.

Run from study/ with the same extract and dependencies as counterfactual.py.
No selection, retraining on August, audit draws, or inference across periods.
The split by lot-code novelty reuses the workbook-derived indicator. Its
complement may include empty or partially familiar lot-code lists.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from counterfactual import inputs


def analyse():
    data, messages, fit, plan, test, candidates, refs, graph = inputs()
    august = test["August"]
    assert np.array_equal(august, data["block"] == 8)
    novel = test["August_new"][august]
    days = data["days"][august]
    assert np.array_equal(np.unique(days), np.arange(1, 29))
    assert graph.price == .10 and graph.tau == .02
    index = tuple(messages[august].T)
    truth = data["y"][august]

    # Reuse the same June classifiers and July planning problem in every row.
    # A1 is the coordinated update under the ordered rule. L0 and P0 have
    # identical physical purchases but differ in their use of extra messages.
    pred, spend = {}, {}
    for key, (labels, costs) in {"A1": candidates["A1"], **refs}.items():
        pred[key], spend[key] = labels[index], costs[index]
        assert np.all(spend[key] * 4 == np.rint(spend[key] * 4))
    assert np.array_equal(pred["L0"], pred["G0"])
    assert np.array_equal(spend["L0"], spend["P0"])
    assert np.array_equal(candidates["A0"][0], candidates["A1"][0])
    wrong = pred["A1"] != truth
    old = pred["L0"] == truth
    new = pred["G1"] == truth

    rows = []
    for group, group_mask in [
        ("all", np.ones_like(novel)), ("other", ~novel), ("new_code", novel)
    ]:
        for first, last in [(1, 28), (1, 7), (8, 14), (15, 21), (22, 28)]:
            use = group_mask & (days >= first) & (days <= last)
            n = int(use.sum())
            assert n > 0

            def count(event):
                return int((event & use).sum())

            def fortieths(key):
                # One classification error costs 1. One panel costs .10 * .25.
                return 40 * count(pred[key] != truth) + int(4 * spend[key][use].sum())

            out = dict(group=group, first_day=first, last_day=last, n=n,
                       errors_A1=count(wrong), J_A1=fortieths("A1") / (40*n),
                       changes_L0_G1=count(pred["L0"] != pred["G1"]),
                       both=count(wrong & old & new), left=count(wrong & old & ~new),
                       entered=count(wrong & ~old & new), neither=count(wrong & ~old & ~new))
            assert sum(out[k] for k in ("both", "left", "entered", "neither")) == out["errors_A1"]
            for key in ("L0", "G1", "P0"):
                correct = pred[key] == truth
                h = count(wrong & correct)
                b = count(~wrong & ~correct)
                gap40 = fortieths("A1") - fortieths(key)
                assert gap40 == 40 * (h-b) + int(4 * (spend["A1"] - spend[key])[use].sum())
                out["h_" + key] = h
                out["b_" + key] = b
                out["rate_" + key] = h / n
                out["gap_" + key] = gap40 / (40*n)
                # Full labels for a descriptive threshold check, no sampled audit.
                out["meets_census_" + key] = bool(50*h <= n and gap40 < 0)
            out["change_h"] = out["h_G1"] - out["h_L0"]
            assert out["change_h"] == out["entered"] - out["left"]
            rows.append(out)

    frame = pd.DataFrame(rows)
    counts = ["n", "errors_A1", "changes_L0_G1", "both", "left", "entered", "neither",
              "h_L0", "h_G1", "h_P0", "b_L0", "b_G1", "b_P0", "change_h"]
    continuous = ["J_A1", "gap_L0", "gap_G1", "gap_P0"]
    for _, part in frame.groupby("group"):
        assert (part.iloc[0][counts] == part.iloc[1:][counts].sum()).all()
        weighted = np.average(part.iloc[1:][continuous], weights=part.iloc[1:].n, axis=0)
        np.testing.assert_allclose(weighted, part.iloc[0][continuous].astype(float), atol=1e-14)
    for _, part in frame.groupby(["first_day", "last_day"]):
        assert (part.iloc[0][counts] == part.iloc[1:][counts].sum()).all()
    full = frame.iloc[0]
    assert (full.n, full.errors_A1, full.changes_L0_G1) == (4300, 403, 1146)
    assert (full.both, full.left, full.entered, full.neither) == (28, 12, 181, 182)
    assert (full.h_L0, full.h_G1, full.h_P0) == (40, 209, 27)
    np.testing.assert_allclose(full[["gap_L0", "gap_G1", "gap_P0"]].astype(float),
                               [-0.03388953488372093, -0.11649418604651163, -0.011098837209302326],
                               rtol=0, atol=1e-14)
    return frame


if __name__ == "__main__":
    result = analyse()
    dest = Path("results")
    dest.mkdir(exist_ok=True)
    result.to_csv(dest / "reference_strata.csv", index=False, float_format="%.12f")
    print(result[["group", "first_day", "last_day", "n", "errors_A1", "left", "entered",
                  "h_L0", "h_G1", "gap_L0", "gap_G1", "change_h"]].to_string(index=False))
