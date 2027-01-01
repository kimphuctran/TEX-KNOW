# TEX-KNOW — Testable Experiments & Knowledge

**English** · [Français](README.fr.md) · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Sampling disagreements to audit changes in textile specification recovery**  
Kim Duc Tran and [Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497) (corresponding author)

Manuscript © 2026 Kim Duc Tran & Kim Phuc Tran · [Citation](CITATION.cff) · [Research materials `e865a63`](https://github.com/kimphuctran/TEX-KNOW/tree/e865a6336c6fdd3ba6022fd51e1f57bad38ad3b0)

[Knitting lab](https://kimphuctran.github.io/TEX-KNOW/) · [Trace a decision](https://kimphuctran.github.io/TEX-KNOW/team.html#policy) · [Compare July policies on August records](https://kimphuctran.github.io/TEX-KNOW/#transfer) · [Source and results](https://github.com/kimphuctran/TEX-KNOW)

Which records should a production team consult to recover an archived fabric weight category? In TEX-KNOW, the GSM label is masked for prediction. The ontology specifies the available fields, the role responsible for each panel and the conditions for disclosure.

In the August replay, requiring a construction lookup before yarn leaves the improved team’s **403 errors** unchanged. The greedy procedure used for comparison changes its predictions on **1,146 records**. The number of previously correct greedy decisions lost by the team rises from **40 to 209**. Identical predictions can therefore lead to different review decisions.

## What changes when access is restricted?

The [original comparison](https://github.com/kimphuctran/TEX-KNOW/tree/f7ff012c18c04f6ebce3d1621970e2a08299906a) used the same two lookups, construction then yarn, for 0.50 credit per record. The raw classifier trained in June made 376 August errors. Combining the two predicted classes using July frequencies gave 494. Both the inputs and the fitting procedure changed. The [replay code](study/access_cost.py) records the [paired outcomes](study/results/access_pair.csv).

For a [controlled comparison](study/controls/results/fitted.csv), each Extra Trees (ET) decoder uses the same July labels and settings. X contains the encoded source fields. P contains each June model’s class scores and winning class. X+P combines both. Q16 to Q2 retain the winners and bin the scores at progressively coarser levels. D keeps only the winners.

| Input | X | X+P | P | Q16 | Q8 | Q4 | Q2 | D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| August errors | 366 | 273 | 269 | 333 | 471 | 419 | 474 | 494 |

P made fewer errors than the historical classifier across all 4,300 August records, but more on the 1,168 records with new lot codes (146 versus 125). With D, even the [best deterministic assignment in hindsight](study/controls/results/floors.csv) loses at least 160 previously correct answers, above the limit of 86.

The CSV files use `H` for D. With the same July decoder, adding the June scores to X accounts for 93 of the 97 fewer errors. On new codes, P still improves on July X (146 versus 183). The reversal concerns the original June classifier. These comparisons reuse August for exploration. Independent confirmation requires a later sample.

The [adaptive comparison](study/controls/results/adaptive_control.csv) uses class messages. At two lookups per record, the fixed pair made 494 errors and adaptive selection made 531. Stopping the full tree after at most three lookups gave 377 errors. Allowing up to four gave 403.

The single actor, coordinated update and dynamic programme follow the same paths in the main comparison. A [switch between owners](study/results/access_cost.csv) measures a change of role along a simulated path. Its [price sensitivity](study/results/access_switch.csv) assumes a surcharge, with no measured labour cost.

Holding the candidate fixed, the [weekly and lot-code analysis](study/results/reference_strata.csv) shows opposite full-label verdicts for replay and recomputation in each of four weeks, and in six of eight week-by-code groups. Of 169 additional losses of previously correct predictions, 89 occur among 1,168 new-code records.

GSM disagreements and rejected production have different meanings. [Only 13 of 81 recorded positive rejection quantities](study/results/outcome_check.csv) fall among the 1,074 disagreements with the recomputed reference. Another 1,797 entries have no recorded rejection quantity. The replay cannot measure physical defect detection. Run `python study/check_extensions.py` to verify these aggregate comparisons.

## Acceptance sampling for updates

Run `python reproduce.py` to check the evidence from the aggregate counts. The fixed plans use one sample of 10%, 25% or 50% of each disagreement set. The scheduled plan checks these prefixes in order, splitting the 5% allowance across the three looks, then checks the census if necessary. At the 87th lost correct decision, an immediate stop preserves the scheduled verdict on every ordering. Against the recomputed reference, the expected number of labels falls from 1,074 to 445.36. The other two comparisons save no labels. These numbers describe sampling from a fixed file of knitting records.

[operating.py](study/operating.py) → [operating.csv](study/results/operating.csv) · [curtailment.py](study/curtailment.py) → [curtailment.csv](study/results/curtailment.csv)

## Scientific Knowledge Discovery with HCLM

My aim is to help scientists decide which observation could overturn a working hypothesis and when the evidence warrants a change in practice. Human-Centered Learning Mechanics (HCLM) gives people a way to specify what progress means, what must be protected and when to stop.

**What a prediction leaves open**

A black-box predictor can rank likely outcomes. A feature attribution may explain that ranking. Neither the score nor the attribution alone tells us whether another measurement is worth its cost, which earlier decisions a change would overturn or who can approve it.

**How I test a proposed change**

Before examining outcomes, state the competing explanations, the feasible tests and the risk limit. Compare the next test with stopping. Record the evidence that would reverse the decision, then let a reviewer accept, defer or reject the change. A predictive component can remain opaque while the decision rule is open to inspection.

**What this lab establishes**

In the knitting records, the same 403 prediction errors lead to opposite audit decisions. The difference comes from how the earlier workflow is implemented after access to yarn records changes. The lab tests the review rule on a fixed log. It does not establish a physical cause of defects.

**Where I would test it next**

Textile recycling could benefit when fibre identification consumes scarce samples. For mixed yarns, compare a composition assay with a construction check before cutting another specimen. In a dyehouse, test whether bath conditions or fibre composition better explain a shade deviation, then repeat the test on independent lots.

[HCLM paper](https://arxiv.org/abs/2605.22940) · [Interpretable models and black boxes](https://arxiv.org/abs/1811.10154) · [Research programme](https://sites.google.com/view/kim-phuc-tran)

[Team sensitivity](study/results/sensitivity.csv) covers 176 two-actor fits and 44 single-actor fits. With ordered access and the full budget, a coordinated update increased August priced loss in 15 of 44 team fits. An improvement on the fitted model can fail on later records. Run `python study/sensitivity.py --verify` to check the published aggregates.

## Try the lab

1. [Replay the trained team](https://kimphuctran.github.io/TEX-KNOW/team.html#policy). Choose a panel prediction to see the next request, alternative costs and remaining budget.
2. [Try the one-step repair](https://kimphuctran.github.io/TEX-KNOW/team.html?policy=repair#policy). It opens yarn first. [Require construction before yarn](https://kimphuctran.github.io/TEX-KNOW/team.html?policy=repair&access=ordered#policy) and inspect the change in the first decision.
3. [Inspect the ontology](https://kimphuctran.github.io/TEX-KNOW/team.html#ontology), [compare three reference procedures](https://kimphuctran.github.io/TEX-KNOW/team.html#references) or [change the available budget](https://kimphuctran.github.io/TEX-KNOW/team.html#frontier).
4. [Review a proposed change](https://kimphuctran.github.io/TEX-KNOW/team.html#review). The illustrative approval stays in the browser.

The two pages also work offline. Extract the repository, keep the JavaScript, CSS and SVG files next to the HTML files and open `index.html`.

## Data and decision model

The source is Toufique Ahmed’s [Knitting-dataset, version 1](https://doi.org/10.17632/vs2vjzkw5h.1), Mendeley Data (2025), released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [dataset article](https://doi.org/10.1016/j.dib.2025.111873) describes the production records. The original workbook dates are in 2022 and the repository description says 2023. We use the month and day sequence in the workbook.

| Split | Records | Use |
|---|---:|---|
| June | 4,401 | Fit the encoders and panel classifiers |
| July | 3,868 | Estimate the joint distribution and choose policies |
| August | 4,300 | Evaluate the frozen policies |
| New lots within August | 1,168 | Check transfer to records with nonempty lot codes and no comma-separated lot token seen in June or July |

The three months contain 12,569 records. The final row is a subset of August. The target is a recorded fabric specification, grams per square metre (GSM), grouped as ≤140, >140 to 200, and >200. Outcomes measure recovery of that specification. The access rule, prices and budget are experimental assumptions. No physical saving or human performance improvement was measured.

| Owner | Panel | Inputs |
|---|---|---|
| Agent A | Machine | Brand, diameter and gauge |
| Agent A | Construction | Fabric construction |
| Agent B | Yarn | Yarn count and composition |
| Agent B | Stitch | Stitch setting |

The [JSON-LD ontology](study/ontology.jsonld) connects these panels to fields and permissions. In the ordered workflow construction must be consulted before yarn. Every panel may be opened once and costs 0.25 credit. Spending on each path must stay within the cap. The main comparison uses a cap of 1 and priced loss **J = classification error rate + 0.10 × mean spend**.

Each panel returns its classifier’s predicted GSM band. Four three-valued messages yield 81 possible tuples. The planning distribution mixes 99% of the July empirical distribution with 1% uniform mass across the 243 combinations of tuples and true classes. The [team learner](study/team.py) uses 64 sweeps and alternating priority. One coordinated update compares all allowed purchases and stopping under the learned continuation.

## Reading the results

### What changes when access is restricted?

| August replay | Any order | Construction before yarn |
|---|---:|---:|
| Improved team’s first request | Yarn | Construction |
| Improved team’s errors | 403 | 403 |
| Mean spend | 0.44959 | 0.54087 |
| Greedy errors | 532 | 1,029 |
| Correct greedy decisions lost | 40 | 209 |
| Upper count from a fixed quarter audit | 50 | 256 |

[Workflow comparison](study/results/ontology_comparison.csv) · [Joint correctness counts](study/results/overlap.csv) · [All 12 access rules at two budgets](study/results/ontology_edges.csv)

The improved policies agree on all 81 tuples. The ordered policy opens one extra panel on 1,570 August records. Among its 403 errors, both greedy procedures are correct on 28 cases, only the original on 12 and only the reordered procedure on 181. Neither is correct on the other 182. The two upper counts differ by 206 because the observed loss of correct decisions increases by 169 and the distance between each count and its audit bound changes by 37.

Without prerequisites, the original team makes 430 errors. The coordinated update matches the single actor and dynamic programming on the August objective. A separate [fixed classifier](study/results/knit_fixed.csv) using the raw construction and yarn fields together makes 376 errors at spend 0.50. That comparison changes both the representation and the acquisition rule.

### How well do policies transfer?

For each reference, a new error is a case the reference gets right and the candidate gets wrong. Divide by the total number of records. **H** below is the largest of the three rates. All three reference procedures respect the construction prerequisite.

- **G1** recomputes greedy actions under the ordered rule.
- **L0** pays for the prerequisite and preserves the earlier procedure’s decisions.
- **P0** buys the same panels as L0 and predicts using every acquired result.

| Design fitted on July | August H | August J | New lots H | New lots J |
|---|---:|---:|---:|---:|
| Minimum fitted loss | 4.860% | 0.14781 | 8.219% | 0.17038 |
| Fitted joint distribution | 3.306% | 0.18041 | 6.358% | 0.20653 |
| Joint TV radius 0.05 | 3.903% | 0.18398 | 6.028% | 0.20285 |
| Exact single-panel probabilities | 5.543% | 0.18854 | 6.315% | 0.20247 |
| All six exact panel pairs | 3.193% | 0.16252 | 3.986% | 0.15681 |
| All pairs and prior TV radius 0.05 | 2.899% | 0.15557 | 4.885% | 0.16795 |

[Optimisation results](study/results/dro_training.csv) · [All frozen replays](study/results/dro_replay.csv) · [Sensitivity curves](study/results/dro_frontier.csv) · [Distribution shifts](study/results/dro_coverage.csv)

The first rule minimises fitted J. The other five first minimise worst new errors over the specified distributions and then minimise fitted J at that limit. The rates integrate over the policy’s random choices. Single-panel and pairwise probabilities are conditional on the true GSM band. TV denotes total variation. Joint TV varies the whole distribution. Prior TV varies the GSM band frequencies.

The fitted minimum H is 2.3865% under the July joint model, 6.0620% with exact single-panel probabilities and 3.0512% with exact pairs. Those are design limits. The table shows performance after transfer. Neither August evaluation distribution lies inside any of the 21 tested uncertainty sets. These sensitivity experiments offer no guarantee on future production.

### How does review work?

The browser uses fixed-sample hypergeometric bounds on disagreements. The illustrative decision requires a strictly negative upper priced loss difference and at most 2% newly lost correct decisions. The latter allows 86 cases in August. Review eligibility and the user’s decision are separate.

A [second audit](study/audit_joint.py) uses exact finite-population tails for both the harm count and the signed difference between harms and benefits. [Fixed plans](study/results/audit_joint_fixed.csv) use level 0.05. The [scheduled analysis](study/results/audit_joint_schedule.csv) samples one random ordering of disagreements and permits early passes at 10%, 25% and 50%, each at level 1/60. Unresolved cases go to a census. The schedule must be fixed in advance. The results describe a fixed log and cannot justify repeatedly drawing new samples until a check passes.

## Project history

My contribution to this joint work draws on my research in 2016–2023 on how to spend a limited inspection budget. In 2026–2027, Kim Duc Tran and I applied that question to disagreements between textile classifiers and shared the experiments here. — Kim Phuc Tran

## Reproduce the study

Run the following commands at the repository root in an extracted, writable copy. Tested with Python 3.12 and Node.js 24. Use normal Python with assertions enabled.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-team.js
node test-ontology.js
node test-reference.js
node test-transfer.js
```

The default Python command checks the stored policy trees, the ontology, the budget constraints, four rational certificates and replay results. It also recomputes the finite-log audit tables. The Node scripts check the browser data and controls. These commands work from the aggregate release. For two checks using only the Python standard library, run `python study/check_frontier.py` and `python study/check_transfer.py`.

| Command | What it recomputes |
|---|---|
| `python reproduce.py --transfer` | Re-solve the transfer experiments from [aggregate tuple counts](study/results/frontier_inputs.json), replay 130 rules on four tables, redraw the transfer figure and regenerate the browser payload. |
| `python reproduce.py --workbook /path/to/production.xlsx` | Verify the raw workbook, build the local extract, refit classifiers and policies, rerun the optimisation and audits, and regenerate all figures and browser data. |
| `python reproduce.py --refit` | Repeat the full computation using the local extract created by the workbook command. |
| `python reproduce.py --controls` | Rebuild the matched comparisons and their checks from the prepared local extract. |
| `python build-transfer.py` | Refresh just the six displayed policies from the replay CSV. |

For a full refit, obtain the **original 21-column Excel workbook** from [Mendeley Data](https://doi.org/10.17632/vs2vjzkw5h.1). The processed CSV has a different schema. [The converter](study/knit_source.py) verifies the SHA-256 digest, normalises text and computes a new-lot flag before dropping the full lot codes. Its derived extract and individual row traces stay local. The public release contains aggregate results, decision rules and synthetic paths through the fitted policies.

Set `WORKERS=1` before a full refit to limit parallel classifier training. Numerical solvers may choose different policies at ties. The [saved rules](study/results/dro_rules.json) specify the reported decisions, and the [tie analysis](study/results/dro_ties.csv) evaluates near-optimal alternatives on the two August samples. Generated figures stay in a local `paper/` directory.

---

Kim Duc Tran & Kim Phuc Tran · GEMTEX, ENSAIT, Université de Lille · International Chair in Data Science and Explainable Artificial Intelligence, Dong A University · [TEX-KNOW on GitHub](https://github.com/kimphuctran/TEX-KNOW)
