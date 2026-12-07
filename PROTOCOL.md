# Protocol: a smaller exact coalition set for SHARQ on Adult

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02 before any cohort configuration was mined. Sealed with `python3 -m prt seal` over this file, the code, the tests and the lockfiles (`results/freeze.json`).

## Question

C*(e, E) in Section 3.1 of arXiv 2412.18522v1 includes, for every rule without attr(e), all of that rule's one-element-removed subsets. Do those coalitions ever change a SHARQ score, and how many coalitions per element does dropping them save on Adult rule sets?

## Hypothesis

For every element e, SHARQ over C_min(attr(e)) equals SHARQ over C*(attr(e)) within 1e-9 relative, and C_min holds at least 10% fewer coalitions per element than C* on each of the 6 cohort rule sets. C_min(a) = {element sets of rules without attribute a} plus {element sets of rules with attribute a, minus their element of a}. Mechanism and mechanism check as in IDEAS.md: the removed share should be larger at lift threshold 0.2 than at 0.05 (bins 4, 10,000 rows, support 0.05).

## Data

UCI Adult, official `adult.data` and `adult.test` (48,842 rows, CC BY 4.0), sha256 in FEASIBILITY.md. Preparation follows the paper's generator as reimplemented in `src/sharq_coalitions.py`: sample with seed 1, drop rows with '?' in occupation or workclass, drop education, marital-status and fnlwgt, keep columns within a 40-element budget, cut numeric columns with more than 10 distinct values into equal-width bins. Apriori (efficient-apriori 2.0.6, confidence 0.5, length up to 8), lift at least 1 + threshold, IS score, max aggregation.

## Evaluation cohort

The generator's 14 configurations reduce to 11 distinct ones. The development slice (bins 4, sample 10,000, support 0.2, lift 0.05) was used before the seal and is excluded. The cohort is fixed now as these 6 (bins, sample, support, lift), run in this order (`COHORT` in `scripts/_common.py`):

1. 4, 10,000, 0.15, 0.05
2. 4, 10,000, 0.1, 0.05
3. 4, 2,000, 0.05, 0.05
4. 3, 10,000, 0.05, 0.05
5. 4, 10,000, 0.05, 0.2
6. 4, 10,000, 0.05, 0.05

Selection rule: span support, sample and bins, and include the lift pair for the mechanism check. The other 4 (bins 5; sample 5,000; lift 0.1; lift 0.15) stay held out and unrun.

## Methods

For each cohort configuration, `scripts/run_extension.py <index>` (index 0 to 5) mines the rule set, groups rules by element set, builds C*(a) and C_min(a) once per attribute, and computes for every element: the naive count (product over other attributes of values + 1), |C*|, |C_min|, and SHARQ over C* and over C_min with exact factorial weights |S|!(|E|-|S|-1)!/|E|!. It also times the scoring pass over each set. `scripts/analyze_extension.py` then writes `results/extension-summary.json`. Commands, each run once:

```
cd <repo>/toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/with_receipt.py <pkg>/results/extension/receipt-<index>.json.gz <adult>/adult.data <adult>/adult.test -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py <index>
<pkg>/environment/.venv/bin/python <pkg>/scripts/analyze_extension.py
```

## Control

SHARQ* over C*, the paper's published exact method, on the same rule set, utility, weights and code path. It is the strongest equally informed control: both sets see the same rules and differ only in the dropped coalitions.

## Primary endpoint

Removed share per rule set: q = 1 - mean |C_min| / mean |C*|, means over the rule set's elements. Target: q at least 0.10 on all 6 rule sets, with no element's score moving beyond 1e-9 relative. Development slice value: q = 0.256 (per element 0.189 to 0.375).

## Analysis plan

- Independent unit: the rule set (configuration). Elements are clustered within a rule set and are not counted as independent.
- Counts and scores are deterministic for a fixed rule set, so there is no sampling error inside a unit; the uncertainty is which configurations the result covers.
- Sample size: if all n rule sets pass, the one-sided 95% lower bound on the share of generator configurations that pass is 0.05^(1/n). The precision floor is 0.6; n = 6 gives 0.607 and n = 5 gives 0.549, so 6 is the smallest cohort that clears it (`results/discriminating-power.json`).
- Discordant-pair floor: not applicable; no paired outcome is compared across units.
- Equivalence margin for a tie: median q below 0.05.
- Decision, in order: refuted if any score moves beyond 1e-9 relative; supported if q is at least 0.10 on all 6; tie if median q is below 0.05; otherwise inconclusive.
- Mechanism check: q at lift 0.2 above q at lift 0.05 (cohort items 5 and 6). Reported beside the decision; it does not change it.
- Seeds: row sampling uses seed 1 for every configuration; nothing else is random.

## Secondary measures

- Paper ordering: naive count above |C*| for every element, and mean naive over mean |C*| of at least 10 on rule sets with 21 or more elements.
- Seconds spent scoring over C* and over C_min per rule set (one run each, not a timing study).
- Rule counts, element-set counts, element counts and mean rule length per rule set, against Table 5.

## Costs

Development slice: 2,690 rules mined and scored in 1.02 s. Support 0.05 on 10,000 rows is unmeasured; Table 5 reports up to 471,474 Adult rules. Cap: 3,600 s per configuration through `prt heavy`, so at most 6 hours, expected far less.

## Rerun tolerance

A clean rerun in a fresh environment from `uv.lock` must reproduce every count exactly and every score within 1e-9 relative. Timings are excluded from the comparison.

## Failure handling

A configuration that times out or crashes keeps its receipt and log; it is not retried into the same file. With fewer than 6 finished rule sets the lower bound falls below the floor and the decision is inconclusive. A code fix after the seal needs an AMENDMENT-<n>.md and a new run directory. Released code is never used in the extension.

## Validation scope

A separate validator, written by a different agent from the raw per-element outputs, recomputes q, the score differences and the decision without importing `src/sharq_coalitions.py` or the scripts. The claim covers Adult only, these 6 configurations, IS score with max aggregation and the single-element setting. It does not cover the multi-element Algorithm 2, other datasets or other aggregations.

## Unrun

- All 6 cohort configurations and the summary (commands under Methods).
- The 4 held-out configurations.
- The validator and the clean rerun.
