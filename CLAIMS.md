# Claims

Every sentence and number planned for the site or the email, with its evidence label and evidence pointers. claims.json holds the same entries with display_values.

## C1

The removed share q = 1 - mean |C_min| / mean |C*| reached the 0.10 target on 5 of 6 Adult rule sets.

- Label: actual local execution
- Evidence: results/extension-summary.json#/removed_share_per_rule_set, results/extension-validation.json#/recomputed/primary_endpoint/rule_sets_at_or_above_0.10

## C2

Removed share per rule set: 0.193 (support 0.15), 0.167 (support 0.1), 0.130 (sample 2,000), 0.0970 (bins 3), 0.313 (lift 0.2) and 0.117 (bins 4, support 0.05, lift 0.05); the median is 0.149.

- Label: actual local execution
- Evidence: results/extension-summary.json#/removed_share_per_rule_set, results/extension-summary.json#/median_removed_share

## C3

Decision under the sealed rule: inconclusive. A supported result needed q of at least 0.10 on all 6 rule sets, and the bins 3 rule set missed at 0.0970; a tie needed a median below 0.05, and the median is 0.149.

- Label: actual local execution
- Evidence: results/extension-summary.json#/decision, results/extension-validation.json#/recomputed/decision, PROTOCOL.md

## C4

Per element, q on the bins 3 rule set runs from 0.041 to 0.146.

- Label: authored diagnostic
- Evidence: results/extension/bins3-sample10000-support0.05-lift0.05.json#/per_element

## C5

Over 164 elements in the 6 rule sets, SHARQ over C_min equals SHARQ over C* within 1.82e-16 by the sealed measure (difference over max(1, |score|)), against a 1e-9 tolerance.

- Label: actual local execution
- Evidence: results/extension-summary.json#/max_relative_score_difference, results/extension-validation.json#/recomputed/elements_total

## C6

The plain relative difference is at most 5.2e-15, and no element has a C* score of zero.

- Label: authored diagnostic
- Evidence: results/extension-summary.json, CONTINUATION.md

## C7

Mechanism check: q at lift threshold 0.2 (0.313) is above q at 0.05 (0.117).

- Label: actual local execution
- Evidence: results/extension-summary.json#/mechanism_check_lift_0.2_above_lift_0.05

## C8

Control (SHARQ* over C*): mean |C*| per element ran from 556 (15 elements, support 0.15) to 6,496 (31 elements, bins 3); mean |C_min| on the same two rule sets was 449 and 5,866.

- Label: actual local execution
- Evidence: results/extension/bins4-sample10000-support0.15-lift0.05.json#/per_element, results/extension/bins3-sample10000-support0.05-lift0.05.json#/per_element

## C9

The naive product count is above |C*| for 164 of 164 elements in 6 of 6 rule sets.

- Label: actual local execution
- Evidence: results/extension-summary.json#/naive_above_c_star_all_elements, results/extension-validation.json#/checks

## C10

Mean naive count over mean |C*| is at least 10 on 5 of 5 rule sets with 21 or more elements (32.2 to 99.0); the 15-element rule set gives 5.44.

- Label: actual local execution
- Evidence: results/extension-summary.json#/naive_to_c_star_ratio_at_least_10_where_21_plus_elements, results/extension/bins4-sample10000-support0.15-lift0.05.json#/per_element

## C11

Released-output replay on the first 2,000 of 71,390 released rules (839 element sets, 34 elements): C* sets equal on 12 of 12 attributes, 11,249 coalitions on each side; against the released Stirling-approximated scores, Kendall tau 0.9964 over 34 elements with the same top 5.

- Label: released-output replay
- Evidence: BASELINE_FIDELITY.md, private/released-check-2000.json

## C12

Development slice (bins 4, sample 10,000, support 0.2, lift 0.05): 2,690 rules and 14 elements; naive count above |C*| for 14 of 14 elements; SHARQ over C* matches full enumeration within 1.3e-15 relative on 14 of 14 elements.

- Label: actual local execution
- Evidence: results/baseline/bins4-sample10000-support0.2-lift0.05.json, BASELINE_FIDELITY.md

## C13

On the development slice, mean naive count over mean |C*| is 6.0 (2,098 against 349), below the stated floor of 10; that rule set has 14 elements over 10 attributes, against 21 to 34 elements in Table 5.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/baseline/bins4-sample10000-support0.2-lift0.05.json

## C14

The cohort of 6 is the smallest that clears the protocol's precision floor of 0.6 (lower bound 0.607), but that bound applies only when all 6 pass; with 5 of 6 passing, no claim is made about the generator's other configurations.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/discriminating-power.json

## C15

The Section 5.2 and Figure 4a magnitudes (mean naive count 2.6M, mean |C*| 13.2K, ratio 197) are not claimed as reproduced.

- Label: unrun
- Evidence: BASELINE_FIDELITY.md

## C16

Scoring times are one run each (C* 0.02 to 0.74 s, C_min 0.02 to 0.54 s per rule set), not a timing study.

- Label: actual local execution
- Evidence: results/extension/bins3-sample10000-support0.05-lift0.05.json#/seconds_scoring_c_star, results/extension/bins4-sample10000-support0.15-lift0.05.json#/seconds_scoring_c_min

## C17

Setup: Python 3.12.13 against the paper's 3.10, efficient-apriori 2.0.6, an Apple silicon laptop against a Windows i7; dropping rows with '?' in occupation or workclass kept 9,422 of 10,000 and 1,879 of 2,000 sampled rows.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, environment/pyproject.toml, results/extension/bins3-sample10000-support0.05-lift0.05.json#/rows_after_prep, results/extension/bins4-sample2000-support0.05-lift0.05.json#/rows_after_prep

## C18

Taking R_S as the rules whose element set is exactly S, the six running-example elements score e1 = -0.53, e2 = 0.53, e3 = e4 = 3.45 and e5 = e6 = 4.67, where the paper prints -0.6, -0.05, -0.05, -0.05, 4.6 and 4.6; the Table 3 IS column equals support times lift without the square root (r1: 0.2 times 5.25 = 1.05).

- Label: authored diagnostic
- Evidence: tests/test_coalitions.py, GAP.md

## C19

Separately implemented local validation: 125 of 125 checks passed and 15 of 15 planted corruptions were rejected; it recomputed the same 6 q values, the median 0.149 and the decision.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/corruption_tests

## C20

Clean rerun: 1,132 fields matched with 0 differences and 24 timing fields excluded; of 328 scores, 10 are bit-identical and the largest relative gap is 5.7e-14 against the 1e-9 tolerance, so the rerun matched within tolerance, not bit for bit.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/scores_bit_identical

## C21

Unrun: the 4 held-out generator configurations (bins 5; sample 5,000; lift 0.1; lift 0.15), a rerun of the baseline development slice, the multi-element Algorithm 2, other datasets, other aggregations, any timing study and a general proof that C_min is exact.

- Label: unrun
- Evidence: PROTOCOL.md, results/rerun.json#/not_rerun

## C22

On 6 UCI Adult rule sets, SHARQ over C_min matched SHARQ* over C* within 1.82e-16 on 164 of 164 elements while holding 9.7% to 31.3% fewer coalitions per element, missing the 10% target on 1 of 6 rule sets.

- Label: actual local execution
- Evidence: results/extension-summary.json, results/extension-validation.json#/recomputed
