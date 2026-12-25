# Causal cohort receipt (synthetic example)

A small independent Python CLI inspired by Papaya's production agent optimization workflow, **not** an integration, a feature-gap assertion, or a causal inference engine. All experiments and labels are synthetic.

## Motivation

Papaya groups agent runs by use case, finds recurring failure patterns, ranks improvements, and monitors regressions after changes. Before attributing an observed improvement to a new prompt, a downstream release reviewer needs to know whether both versions were evaluated on sufficiently matched, unchanged contexts. A model upgrade or a new grading rubric can turn a failing result into a passing result independently of the prompt change.

## Run

Python 3.9+; standard library only, no credentials/network needed.

```sh
python main.py demo.json
python -m unittest -v
```

The demo exits 1 (HOLD). In a fictional library assistant, five cases have known outcomes on both sides: baseline passes 2/5 and candidate 4/5. But only three pairs satisfy the declared controls, and both pass 2/3 on those pairs. The candidate improves title search but regresses on reservations; the two other apparent improvements have changed model and rubric, respectively. A sixth case has no verified candidate outcome. The receipt blocks release according to the deliberately strict toy policy, rather than attributing the raw change to the new prompt.

## Fixture contract

Declare the exact expected baseline and candidate prompt revisions and a nonempty manifest of case IDs. Each run supplies its case ID, prompt revision, model, tool contract, case revision, rubric, environment, and independently evaluated pass label (boolean or null for unknown). Duplicate IDs/malformed inputs are INVALID. Descriptive complete pairs include all expected pairs where both outcome labels are known, even when controls differ. Controlled pairs additionally require both expected prompt revisions and equality of all five control identities. A controlled pass-to-fail is a regression. Unexpected cases, missing/unknown or confounded cases, controlled regression, and no controlled fail-to-pass improvement block the illustrative gate. READY exits 0, HOLD exits 1, INVALID exits 2.

The identity labels are adapter-provided assertions, not measured artifacts; a real integration must collect accurate immutable digests, use independent outcome verification, hold all relevant factors fixed, and obtain sufficient repeated randomized runs and uncertainty estimates. A single matched trial does not prove causality or statistical significance. The toy gate neither measures latency/cost nor replaces Papaya's own regression analysis.

## Verified sources (December 25, 2026)

- [YC company profile](https://www.ycombinator.com/companies/papaya): Fall 2026, active, three-person startup, San Francisco; agent optimization using actual traces.
- [YC jobs](https://www.ycombinator.com/companies/papaya/jobs): no listings on the YC platform at check time.
- [Papaya official workflow](https://papaya.fyi/docs/how-it-works): evidence-linked recommendations and human review.
- [Papaya research](https://papaya.fyi/research): checks recurring issues across settings, model routing and validation.
- [Papaya's trace optimization guide](https://papaya.fyi/articles/turn-agent-traces-into-improvements): grouping by task, finding patterns, measuring real traffic after change.

No live company systems, models, customer data, or external actions were used in this prototype.
