# Baseline fidelity

Reported, Ours and Tolerance were written on 2026-12-02 before either baseline command ran. Verdict was added after.

## Reported

- Figure 4a of arXiv 2412.18522v1 (page 11), Adult bars: on average 2.6M naive coalitions and 13.2K SHARQ* coalitions per element, a ratio of about 197. The average is over every element of the 14 Adult rule sets in Table 5 (563 to 471,474 rules, 21 to 34 elements, average rule length 3.8 to 6.8).
- Section 3.1: SHARQ* returns exactly the SHARQ value (proposition with proof).
- The authors release one output on the target path: the Adult case-study rule set `Rules/example_adult.csv` (71,390 rules) in the unlicensed repository at commit 3b45488. They release no coalition counts and no per-instance configurations for Figure 4.

## Ours

Two checks, both on development data only.

1. Released-output replay (private, because the code has no license): the first 2,000 rules of the released rule set go through the released code's coalition builder and scorer and through our reimplementation (`src/sharq_coalitions.py`). Script: `private/check_released_cstar.py`.
2. Development slice of our own pipeline: one Adult configuration, bins 4, sample 10,000, support 0.2, lift threshold 0.05. It is one of the 14 generator configurations and is excluded from the evaluation cohort. Script: `scripts/run_baseline.py`.

Setting differences from the paper:
- Data: the official UCI files (`adult.data` plus `adult.test`, 48,842 rows) instead of the repository's `adult.csv` copy. Row order may differ, so `sample(random_state=1)` picks different rows.
- Python 3.12.13, pandas 2.3.3 and efficient-apriori 2.0.6 against the paper's Python 3.10. Laptop: Apple silicon, not the paper's Windows i7.
- Scores use exact factorial weights. The released code uses a Stirling approximation for coalition sizes of 3 or more; check 1 measures the effect.
- One rule set instead of 14, so the magnitude can differ from the 14-set average.

## Tolerance

- Check 1: per-attribute C* sets equal to the released code's sets for every attribute (tolerance 0). Scores are reported, not gated, because the released weights are approximate.
- Check 2, ordering (gating): the naive count exceeds |C*| for 100% of elements, and the ratio of mean naive count to mean |C*| is at least 10.
- Check 2, exactness (gating): SHARQ over C* matches full enumeration within relative difference 1e-9 on every element whose naive count is at most 200,000.
- Check 2, magnitude (reported only): mean naive count and mean |C*| each within a factor of 10 of 2.6M and 13.2K. A miss here is expected for a single high-support rule set and does not fail the baseline.

## Verdict

Filled 2026-12-02 after both commands ran (actual local execution; receipts `results/baseline/receipt-dev-slice.json.gz` and, private, `private/receipt-released-check-2000.json.gz`).

- Check 1, within tolerance (released-output replay): on the first 2,000 released rules (839 element sets, 34 elements), our C* sets equal the released code's sets on 12 of 12 attributes, 11,249 coalitions on each side. Exact against released scores: Kendall tau 0.9964 over 34 elements, largest absolute difference 0.0145, same top 5. On this slice the naive count exceeds |C*| for 34 of 34 elements, with means 805,858 against 924 (ratio 872).
- Check 2, ordering and exactness within tolerance: naive count above |C*| for 14 of 14 elements; SHARQ over C* matches full enumeration on 14 of 14 elements, largest relative difference 1.3e-15.
- Check 2, ratio outside tolerance: mean naive count 2,098 against mean |C*| 349, a ratio of 6.0 against the stated floor of 10. Magnitude is also outside a factor of 10 (reported only).
- Discrepancy decision: the development rule set has 14 elements over 10 attributes (9,422 rows after removing '?' rows; native-country dropped by the 40-element budget), below the 21 to 34 elements of Table 5. The naive count is a product over attributes, so fewer elements shrink it by orders of magnitude, while the 34-element released slice gives a ratio of 872. The tolerance is not changed after the fact. The reproduction claim is limited to the ordering and to exactness; the 197 ratio and the Figure 4a magnitudes are not claimed as reproduced. The cohort records element counts, and the ratio of at least 10 is checked there as a secondary measure on rule sets with 21 or more elements.
