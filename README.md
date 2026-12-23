# TEX-KNOW · Sequential experimental design with XAI and HCLM

[Open the lab](https://kimphuctran.github.io/TEX-KNOW/) · [Français](https://kimphuctran.github.io/TEX-KNOW/?lang=fr) · [Nederlands](https://kimphuctran.github.io/TEX-KNOW/?lang=nl) · [Tiếng Việt](https://kimphuctran.github.io/TEX-KNOW/?lang=vi) · [21 December settings](https://kimphuctran.github.io/TEX-KNOW/?scenario=readme)

Which observation can change a decision, and what follow-up will the budget still allow? Compare a one-step ranking with a complete contingent plan. **Every likelihood, cost and example is synthetic.** The app teaches decision analysis. Its scores measure performance inside an assumed probability model. They establish no material properties, diagnoses, educational outcomes or qualification claims.

![From a problem through evidence and human review to independent replication](discovery.svg)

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
