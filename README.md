# TEX-KNOW · Sequential testing under a hard budget

[Open the lab](https://kimphuctran.github.io/TEX-KNOW/) · [Français](https://kimphuctran.github.io/TEX-KNOW/?lang=fr) · [Nederlands](https://kimphuctran.github.io/TEX-KNOW/?lang=nl) · [Tiếng Việt](https://kimphuctran.github.io/TEX-KNOW/?lang=vi) · [21 December settings](https://kimphuctran.github.io/TEX-KNOW/?scenario=readme)

Which observation can change a decision, and what follow-up will the budget still allow? Compare a one-step ranking with a complete contingent plan. The original five-domain lab uses illustrative probabilities. The cooperative replay draws on a separate study of public production and sensor records.

![From a problem through evidence and human review to independent replication](discovery.svg)

## Can a single policy preserve correct decisions across three procedures?

[Compare the references](https://kimphuctran.github.io/TEX-KNOW/team.html#references) · [Change the budget and information](https://kimphuctran.github.io/TEX-KNOW/team.html#frontier) · [Check the certificates](study/check_frontier.py)

Suppose a construction lookup is required before yarn. Three procedures can respect that order. G1 recomputes greedy actions. L0 pays for the prerequisite and preserves the earlier labels. P0 uses L0's purchases and includes every purchased result at the final decision. When a candidate is wrong and a given reference was right, count a new error against that reference. The rate uses all records as denominator. The design minimises the largest of the three rates with a per-path cap. The references stay fixed when the candidate's cap changes.

| Full budget and four three-valued messages | Minimum worst rate |
|---|---:|
| Smoothed July planning law, private randomisation | 2.3865% |
| Same law, deterministic candidate | 2.5020% |
| July conditional marginals known, dependence unrestricted | 6.0620% |
| August empirical law, optimised with hindsight | 1.7486% |

Under the July fit a 2% limit is infeasible even with all messages. The least-cost rule at 2.5% reaches 3.5879% on August replay. The August optimum uses evaluation labels and is a diagnostic only. The limits and the disclosure rule are illustrative.

The [frontier outputs](study/results/frontier_floors.csv) include [frozen rule transfer](study/results/frontier_transport.csv), [priced optimisation](study/results/frontier_priced.csv) and [marginal sensitivity](study/results/robust_family_knit.csv). Run python study/check_frontier.py on the aggregate tables without downloading records. See [REPRODUCE.md](REPRODUCE.md) for all checks.

## Textile ontology and access rules

[Explore the ontology](https://kimphuctran.github.io/TEX-KNOW/team.html#ontology) · [RDF graph in JSON-LD](study/ontology.jsonld) · [Full and half budgets](study/results/ontology_edges.csv) · [Paired August results](study/results/ontology_comparison.csv)

The knitting process connects equipment, yarn, stitch settings and fabric construction to a fabric specification. Four panels read six input fields. A panel releases one predicted band. The recorded mass per unit area (GSM) stays hidden. Ownership, access rules, review limits and panel costs describe the experimental workflows. The workbook supplies the recorded fields.

Select **One-step repair** and the **25%** review plan. Turn on **Require construction before yarn**. This hypothetical rule gives the production team the first opportunity to reveal a construction prediction. Any construction result unlocks the yarn panel for agent B. Both the candidate and the greedy reference have been recomputed under this rule.

| Full cap, price 0.10 | Base workflow | Construction first relative to yarn |
|---|---:|---:|
| Admissible partial histories | 256 | 208 |
| First improved purchase | Yarn | Construction |
| Improved errors | 403 | 403 |
| Improved mean spend | 0.44959 | 0.54087 |
| Greedy errors | 532 | 1,029 |
| Upper bound on new errors | 50 | 256 |
| Eligible for review at a 2% limit | Yes | No |

Across all 81 possible output tuples the two improved rules agree on the label. The prerequisite costs an additional panel for 1,570 of 4,300 August records. The review outcome changes because the revised greedy comparator is correct on a different set of cases. Human approval remains separate. These are stored-data experiments. A mill would need to validate its own rules.

## Cooperative testing on knitting records

[Open the ontology, MARL, XAI and HCLM replay](https://kimphuctran.github.io/TEX-KNOW/team.html) · [Study code](study/) · [Computed results](study/results/) · [Reproduction guide](REPRODUCE.md)

The two agents request information from disjoint groups of panels. Agent A controls the machine and construction panels. Agent B controls the yarn and stitch panels. Both see only the history of purchases and responses. Under a shared hard cap, they learn to request a panel or pass. When both request, priority alternates by depth.

In the replay, select a prediction at each branch to follow the learned team or its one-step improvement. The explanation compares the chosen purchase with each feasible alternative under the same continuation. A negative margin indicates a cheaper alternative in expected loss. In the separate review panel, inspect the upper bound on the loss difference and the fraction of previously correct cases put at risk. A reviewer can hold an eligible change. The demo never issues a production approval.

| Frozen policy | August errors out of 4,300 | Mean information use | Objective |
|---|---:|---:|---:|
| Greedy | 532 | 0.34459 | 0.15818 |
| Two agents | 430 | 0.54419 | 0.15442 |
| Coordinated improvement | 403 | 0.44959 | 0.13868 |
| One agent | 403 | 0.44959 | 0.13868 |
| Dynamic programming | 403 | 0.44959 | 0.13868 |

The objective adds 0.10 times normalised information use to the error rate. The held-out task recovers an existing areal-weight category. Panels and prices are experimental choices. The team improved on the single actor in 6 of 70 settings, tied in 51 and lost in 13. On the last gas batch the improved rule introduced 243 errors on previously correct cases, exceeding the illustrative 2% protection limit even though the total objective improved against greedy.

Check the browser paths with `node test.js`, `node test-team.js` and `node test-ontology.js`. For data provenance, training, audit design and Python commands, see [REPRODUCE.md](REPRODUCE.md).

## Reproduce the counterexample

Select **Counterexample**. The textile weights are 25, 30 and 45, with four credits and a price of 0.01 per credit. The four test rows follow the order of the [21 December 2026 model](https://github.com/kimphuctran/TEX-KNOW/blob/64c443c611a6a34ca2055828483e9ad3e3e16cf2/model.js).

| Policy | First test | Expected terminal error | Expected credits | Objective J |
|---|---|---:|---:|---:|
| Stop now | None | 0.55000 | 0 | 0.55000 |
| Greedy | Conditioned coupon | 0.32650 | 3 | 0.35650 |
| Precommit to imaging and yarn | Either order | 0.15478 | 4 | 0.19478 |
| Dynamic programming | Weave imaging | 0.15478 | 3.318 | 0.18796 |

The one-step net benefit is 0.19350 for the conditioned coupon and 0.19300 for imaging. Imaging preserves two credits. Its positive branch stops (probability 0.341), while its negative branch takes yarn strength. Select a policy, approve the proposed test and choose a simulated result. Reset and compare opposite branches. Try a price of 0.011 and then 0.11. The plot samples prices, so use the numeric input near ties.

**README · 21/12** restores weights 40, 35, 25 with six credits and price 0.03. Both policies start with yarn strength and achieve 0.23382. The initial yarn signal probability is 0.42, its one-step net gain is 0.234, and the dry coupon gives zero immediate error reduction despite a positive probability of 0.5885. The [historical README](https://github.com/kimphuctran/TEX-KNOW/blob/64c443c611a6a34ca2055828483e9ad3e3e16cf2/README.md) defines the original exercise.

## Decision model

Each scenario assumes one of three mutually exclusive states, known binary likelihoods and conditionally independent signals given the state. Each test is available once. Use **Likelihoods & transfer** to inspect the full table. Initial weights are normalised. Each observed signal multiplies the current state probabilities by its likelihoods, followed by normalisation.

- A wrong terminal label costs one. The best current error is R(p) = 1 − max(p). Stopping assigns a most probable label in the mathematical model.
- J is expected terminal error plus λ times expected credits. Every possible path must fit the budget.
- Greedy chooses the largest immediate reduction in expected error less λ times the test cost. It stops if no affordable unused test exceeds 1e-10 in net benefit.
- Dynamic programming compares stopping with every feasible test, including those with zero or negative immediate net benefit. Q is the cost penalty plus the probability-weighted optimal values after the two outcomes. Smaller values are better. The green row marks the optimal first test. The browser treats score differences below about 1e-13 as ties, favouring stopping then listed order.
- The tree gives conditional probabilities. All displayed objectives exclude sunk costs. A reviewer can switch policy between observations. Each forecast assumes that the selected policy will be followed thereafter.

**Human review.** Approval alone, cancellation and deferral leave beliefs and credits unchanged. Deferral suspends the exercise without assigning a real-world label. Only observed outcomes update the model. The JSON file records the scenario, actions, forecasts, observed history, policy trees and mean pre-update Brier score. Chosen outcomes cannot validate calibration. Reset clears the record and retains current inputs.

## Other fields

Each link loads its own illustrative parameters. A deployment needs domain-specific loss, costs, representative data, review authority, checks for multiple mechanisms and independent validation.

| Lab | Rival explanations | Independent check |
|---|---|---|
| [Textiles](https://kimphuctran.github.io/TEX-KNOW/?scenario=textile) | Fibre damage, distorted weave, weak interface | New batches and a second laboratory |
| [Batteries](https://kimphuctran.github.io/TEX-KNOW/?scenario=battery) | Calendar ageing, cycle wear, contact loss | Separate lots with matched histories |
| [Manufacturing](https://kimphuctran.github.io/TEX-KNOW/?scenario=factory) | Tool wear, gauge drift, feed variation | Independent gauge and production line |
| [Education](https://kimphuctran.github.io/TEX-KNOW/?scenario=education) | Concept gap, tool reliance, language barrier | Unseen tasks, later cohort and fairness review |
| [Water networks](https://kimphuctran.github.io/TEX-KNOW/?scenario=water) | Leak, meter bias, demand shift | Held-out districts and seasons |

## Run and replay

Open index.html alongside model.js and lab.js. No server, accounts or packages are needed. Run `node test.js` for 633 ordered histories, 225 scenario comparisons and objective checks. Replay a version 2 export with the following command.

```sh
node -e "const r=require('./tex-know.json'),t=require('./model'); console.log(t.engine(r.model,r.prior).replay(r.history,r.budget))"
```

## Research context

The [Bayesian design review](https://doi.org/10.1214/ss/1177009939), [sequential design by dynamic programming](https://arxiv.org/abs/1604.08320) and [cost-sensitive feature acquisition](https://doi.org/10.1016/j.patcog.2006.11.008) provide the decision-theoretic background.

- K. D. Tran, T. T. H. Ho and K. P. Tran. “Human-Centered Reliable AI and Decision Support: From Model Evidence to Accountable Action.” Chapter 8 in K. P. Tran (ed.), [Reliable AI Systems: Federated, Explainable, and Physics-informed Intelligence](https://link.springer.com/book/9783032484055), Springer.
- K. P. Tran. *Human-Centered Learning Mechanics: Control, Calibration and Governed Action for Industrial AI Decision Systems*. Springer Nature, in press.

TEX-KNOW research concept · [Kim Phuc Tran](https://sites.google.com/view/kim-phuc-tran).
