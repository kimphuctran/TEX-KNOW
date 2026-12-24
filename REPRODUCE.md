# Reproducing TEX-KNOW

The two browser labs work from an extracted copy of the repository. Open index.html or team.html. The code only reads local data. Python numerical checks require the packages in requirements.txt. Tests use Python 3.12 and Node 24.

```sh
python -m pip install -r requirements.txt
node test.js
node test-team.js
node test-ontology.js
python reproduce.py
```

The Python command checks the published tables, protected-risk thresholds and both complete policy traces. The separate `python reproduce.py --controls` command regenerates the synthetic menus, rational partition and LP checks. The historical 21 December model is frozen in original/origin. The comparison engine is in original/site.

## Several reference procedures

Run the following commands at the root.

    python study/check_frontier.py
    python study/robust_family.py
    node test-reference.js

The first command uses only the Python standard library. It checks the full-budget mixed optima by exact rational primal and dual substitution, traverses five frozen policies on every one of 81 message tuples and checks 20 transfers. The second runs the robust linear programme, compares it with 48 direct finite games and tests two families of analytical examples. The browser test checks the comparison and budget controls.

For the knitting analysis the order is machine, construction, yarn, stitch. Each message takes values 0, 1 or 2. In frontier_inputs.json, aggregates are indexed in lexicographic tuple order, stitch varying fastest. Counts within each tuple follow the three GSM classes. Names G1, L0 and P0 index the recomputed greedy, replay and posterior procedures. No individual row is needed. The planning table adds 1% uniform mass to the July empirical distribution by mixing at weights 0.99 and 0.01. In frontier_rules.json states use -1 for hidden messages. Action i >= 0 buys panel i. A negative action a emits class -a-1. The input labels are reference decisions at each tuple. All prices are 0.10 and each panel costs a quarter credit. In paired_audit.csv A0 and A1 denote improved candidates under free and ordered access respectively.

After preparing the knitting extract, the following commands rebuild the new results in isolation.

    cd study
    python counterfactual.py
    python frontier.py
    python robust_family.py --knit
    python plot_frontier.py
    python check_frontier.py

The full command with --workbook runs these steps automatically. Solver tolerances affect the floating-point outputs. Full-cap deterministic rates are checked with a separate Pareto recursion on integer counts during refitting. Priced optima use numerical LP or MILP. Numerical tolerances and alternative optimal policies may affect replays on a new law. The shipped rules fix the solution used here. The audits describe fixed retrospective scenarios. A prospective global verdict would require a prespecified family, candidate and plan. A conjunction with every comparison required to pass has level 0.05 when each comparison has level 0.05. Simultaneous interval reporting in three_refs.csv instead uses 0.05/3.

## Refit the team

Download the original production workbook from [Ahmed, knitting-dataset v1, Mendeley Data](https://doi.org/10.17632/vs2vjzkw5h.1) (CC BY 4.0). Use the 21-column Excel file. The 38-column processed CSV is a different file. The conversion script checks the original SHA-256 digest and creates a local analysis extract. The workbook dates give June to August 2022 and the description says 2023. Only the month and day sequence is used. Raw records and row-level traces are excluded from this repository.

```sh
python reproduce.py --workbook /path/to/production.xlsx
python reproduce.py --full --workbook /path/to/production.xlsx
```

The first command refits the knitting models, produces textile-specific results with a knit suffix and regenerates team-data.js and ontology-data.js. The second additionally downloads and checks the raw archives from [UCI hydraulic systems](https://doi.org/10.24432/C5CW21) and [UCI gas drift](https://doi.org/10.24432/C5RP6W), then regenerates the combined results. The gas archive describes research use only. No raw sensor archive is tracked.

The knitting task uses June for classifiers, July for a joint model of panel messages and labels, and August for evaluation. Cooler settings are rotated as train, planning and evaluation groups. Gas batches 1–6 train the classifiers, 7 determines the policy, and 8–10 are held out. The 1,168 new-lot rows are nested inside August. The 70 comparisons exclude that subset and reuse observations across caps and prices.

## How the graph enters planning

The JSON-LD file in `study/ontology.jsonld` includes the vocabulary, source fields, process descriptions, four panels, two agents and two workflows. A workflow links to a review plan and a human reviewer. The baseline has no prerequisites. The alternative requires an observed construction message before yarn. This is a restriction on record access. It says nothing about the causal influence of construction on yarn. Hydraulic and gas experiments retain their original panel definitions.

- Run `python study/check_ontology.py` from the root to read the graph with RDFLib, execute the material query below, reject 11 corrupted graphs, count valid histories and check all published comparisons. No workbook is required.
- The closed-world checks in `ontology.py` require a unique owner and positive cost for each panel. They keep the target outside the allowed fields, validate the source mappings and reject cycles. The transitive closure of predecessors is applied before greedy selection, Bellman optimisation, proposal training, coordinated improvement and explanation. Class zero is an observed symbol. A missing panel has a separate code.
- `ontology_study.py` fits the same six-field representation for both workflows. It computes the paired comparisons and generates `ontology-data.js` for the alternative workflow. The base trees remain in `team-data.js`. For each scenario preselect the comparator, audit size and risk limit. Each numerical decision concerns a separate fixed plan.
- `ontology_edges.py` changes the graph one ordered pair at a time. At each cap it solves both exact planning problems on the same July law. In `ontology_edges.csv`, `affected_mass` is the probability that the unrestricted optimum buys the successor but skips its predecessor. `overflow` is the probability that adding the predecessor exceeds the cap. Here the bound equals overflow plus 0.025 times the difference between affected mass and overflow. The exact numerators and common integer denominator are provided. Bounds concern the fitted law. The error counts use held-out August records.

The query returns the two columns yarn and composition, owner B and prerequisite Construction.

```sparql
PREFIX tk: <https://kimphuctran.github.io/TEX-KNOW/ontology#>
SELECT ?owner ?column ?prior WHERE {
  tk:Knitting tk:usesMaterial ?subject .
  ?p tk:about ?subject ; tk:ownedBy ?owner ; tk:usesField/tk:column ?column .
  tk:Ordered tk:hasRule ?r .
  ?r tk:afterPanel ?p ; tk:beforePanel ?prior .
}
```

## Reading the results

- `study/team.py` fits two tabular proposal policies by 64 model-based cooperative reinforcement learning sweeps. It also fits a single actor, reverses initial priority at the focal setting and evaluates ten perturbed initialisations. Every state excludes unaffordable and repeated requests. The coordinated update minimises the frozen continuation once. Its implementation independently checks the decomposition of nominal gain.
- `study/results/team.csv` includes the actor, cost cap, price, objective J, paired greedy objective ref_J, DP objective dp_J, maximum path cost and planning scores. The raw team is coded team, the improvement repair, the single actor solo and the priority ablation reverse. The complete August policy trees in team_trace.json and repair_trace.json include the counterfactual costs of stop and all feasible purchases.
- `study/release_audit.py` inverts two hypergeometric tails on a frozen log. At most 2% of records may lose a previously correct prediction and the upper bound on excess objective must be negative. Each prespecified sample size has joint coverage of at least 95% separately. Do not select among runs based on the audited labels. The probability in audit_power.csv is calculated retrospectively over all sample outcomes given the full log. It measures the chance of numerical eligibility, never the probability that a reviewer will approve.
- `study/leaf_audit.py` checks compatible paths. `study/protected.py` verifies the new-error constraint against the coupon and fixed-pair incumbents. `study/rollout.py` tests menus up to 128 binary tests. Exact optimisation on that grid stops at 32 tests. The learned team experiments use four or five panels.
- All empirical comparisons concern logged information. Costs are scenarios. There was no factory intervention or human-subject evaluation. Per-case verification and estimated probabilities require their own data quality checks.
