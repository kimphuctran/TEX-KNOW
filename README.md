# TEX-KNOW · Scientific Discovery with XAI and HCLM

[Open the interactive lab](https://kimphuctran.github.io/TEX-KNOW/) · [Academic profile](https://sites.google.com/view/kim-phuc-tran) · [Springer volume](https://link.springer.com/book/9783032484055)

**Why did a woven composite lose strength, and which experiment could change our explanation?** TEX-KNOW explores scientific discovery as a sequence of questions, competing hypotheses, informative measurements and human decisions. This teaching implementation uses synthetic data. It makes no claim of experimental validation or material qualification.

![Scientific discovery from problem definition to evidence, review and independent replication](discovery.svg)

## Try a counterexample

1. Keep six credits and a penalty of 0.03. Yarn strength ranks first. A dry coupon often gives a positive signal, yet its result cannot change the leading hypothesis at the initial prior.
2. Approve the yarn test and select a negative signal. Inspect the new ranking and decide whether to test again.
3. Reset and change only the signal. Compare the follow-up decision. Then set the budget to one credit and inspect why the system defers.
4. Export the JSON record to inspect the model assumptions, decisions and observations. Reset clears the record and retains the selected budget and penalty.

## How the experiment is chosen

The model assumes one dominant mechanism among fibre damage, weave distortion and a weak interface. The prior is (0.40, 0.35, 0.25). The table in the lab exposes the complete likelihood model. Each binary test may be used once. Given the mechanism, test outcomes are assumed independent.

For belief vector p the loss is one for an incorrect mechanism and zero otherwise. The minimum expected loss is R(p) = 1 − max(p). For experiment e, multiply each prior weight by the likelihood of the observed outcome and normalise to get the posterior. Before observing the result, compute

    gain(e) = R(p) − Σ_z P(z | p,e) R(posterior after z)
    net(e)  = gain(e) − penalty × cost(e)

**Explainable AI (XAI)** exposes both possible outcomes, their probability, expected loss reduction and cost. At the initial settings the yarn signal has probability 0.42. Expected error falls from 0.600 to 0.306, giving a net gain of 0.234. The dry coupon has zero expected reduction in classification error despite a positive-signal probability of 0.5885. Other objectives, such as entropy reduction, can rank these tests differently.

**Human-Centered Learning Mechanics (HCLM)** informs this simplified control loop. Only affordable unused tests with positive net gain qualify. The reviewer can defer, approve or cancel before observing a signal. Only an observed outcome changes the belief state. The mean Brier score tracks squared forecast errors before updates. User-selected outcomes cannot establish calibration. The policy is one-step and may overlook useful sequences. A leading hypothesis still needs independent replication and tests against alternative explanations.

## Future research and transfer to other disciplines

| Field | Competing explanations | Discriminating evidence | Independent check |
|---|---|---|---|
| Textile composites | Fibre damage, weave distortion, weak bonding | Yarn testing, imaging, conditioned coupons | New batch and laboratory |
| Energy storage | Calendar ageing or cycling effects | Matched storage and cycling histories | Separate cell lots |
| Manufacturing | Tool wear or sensor drift | Independent gauge and reference part | Second production line |
| Education | Conceptual gap or dependence on a tool | Matched unaided and assisted exercises | Unseen tasks in a later cohort |

The reusable element is the question of which observation would change a decision. A new field needs its own mechanisms, uncertainty model, costs, validation criteria and human authority. The textile probabilities have no validity outside this simulation.

- **Evidence quality.** Link specimens to process history, conditioning, measurement units and lab protocols. Estimate likelihoods from held-out batches and study how results change when mechanisms coexist.
- **Sequential design.** Compare one-step selection, multi-step policies, fixed sequences and random selection under equal budgets. Report error, calibration, cost and deferral frequency across independent runs.
- **Scientific validation.** Pre-register hypotheses and falsification criteria. Test a new batch in a second laboratory before transferring an explanation. Track disagreements and revisions in an evidence graph.

## Run locally

Open index.html alongside model.js and discovery.svg. No build, packages, accounts or network connection are required for the simulation. Run `node test.js` to check Bayesian updates, feasibility, deferral, scoring and 633 possible ordered histories including the empty history. To replay an exported file locally, run `node -e "console.log(require('./model').replay(require('./tex-know.json').history))"`.

## Research context

- K. D. Tran, T. T. H. Ho and K. P. Tran. “Human-Centered Reliable AI and Decision Support: From Model Evidence to Accountable Action.” Chapter 8 in K. P. Tran (ed.), [Reliable AI Systems: Federated, Explainable, and Physics-informed Intelligence](https://link.springer.com/book/9783032484055), Springer. Chapter published, online version forthcoming. The TEX-KNOW perspective motivates this independent simulation.
- K. P. Tran. *Human-Centered Learning Mechanics: Control, Calibration and Governed Action for Industrial AI Decision Systems*. Springer Nature, in press.

TEX-KNOW research concept · Kim Phuc Tran and Xianyi Zeng. This repository contains original demonstration code and illustrative parameters only.
