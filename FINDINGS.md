# Findings

Paper: SHARQ: Explainability Framework for Association Rules on Relational Data (Ben-Efraim, Davidson, Somech; arXiv 2412.18522v1, SIGMOD 2025). This is an independent study of that paper; it is not affiliated with or endorsed by its authors.

Question. For every rule without attr(e), the exact coalition set C*(e, E) of Section 3.1 also keeps each of that rule's one-element-removed subsets. We tested a smaller set, C_min(attr(e)): the element sets of rules without attr(e), plus the element sets of rules with attr(e) after their element of attr(e) is removed. Does dropping the other coalitions change any SHARQ score, and how many coalitions per element does it save?

## Primary result

- The removed share q = 1 - mean |C_min| / mean |C*| reached the 0.10 target on 5 of 6 Adult rule sets: 0.193 (support 0.15), 0.167 (support 0.1), 0.130 (sample 2,000), 0.0970 (bins 3), 0.313 (lift 0.2) and 0.117 (bins 4, support 0.05, lift 0.05). The median is 0.149.
- Decision under the sealed rule: inconclusive. A supported result needed q of at least 0.10 on all 6 rule sets, and the bins 3 rule set missed at 0.0970 (per element 0.041 to 0.146). A tie needed a median below 0.05; the median is 0.149.
- No score moved. Over 164 elements in the 6 rule sets, SHARQ over C_min equals SHARQ over C* within 1.82e-16 by the sealed measure (difference over max(1, |score|)), against a 1e-9 tolerance, so the refutation condition did not fire. As an authored diagnostic, the plain relative difference is at most 5.2e-15, and no element has a C* score of zero.
- Mechanism check, reported beside the decision and not part of it: q at lift threshold 0.2 (0.313) is above q at 0.05 (0.117), as predicted.

Evidence: actual local execution (results/extension-summary.json), confirmed by separately implemented local validation and a clean rerun (see Evidence checks).

## Control

The control is SHARQ* over C*, the paper's exact method, run on the same rules with the same utility, weights and code path. Its scores are the reference for the exactness result above. Mean |C*| per element ran from 556 (15 elements, support 0.15) to 6,496 (31 elements, bins 3); mean |C_min| on the same two rule sets was 449 and 5,866.

The paper's ordering holds as a secondary measure: the naive product count is above |C*| for 164 of 164 elements in 6 of 6 rule sets. Mean naive count over mean |C*| is at least 10 on 5 of 5 rule sets with 21 or more elements (32.2 to 99.0). The 15-element rule set gives 5.44 and is outside that criterion.

## Baseline

- Released-output replay on the first 2,000 of 71,390 released rules (839 element sets, 34 elements): our C* sets equal the released code's sets on 12 of 12 attributes, with 11,249 coalitions on each side. The released scores use a Stirling approximation of the weights; against them our exact scores give Kendall tau 0.9964 over 34 elements and the same top 5.
- Development slice (bins 4, sample 10,000, support 0.2, lift 0.05; kept out of the cohort): 2,690 rules and 14 elements. The naive count is above |C*| for 14 of 14 elements, and SHARQ over C* matches full enumeration within 1.3e-15 relative on 14 of 14 elements.

## What failed

- The registered target. The bins 3 rule set gave q = 0.0970, below 0.10, so the hypothesis is not supported as registered.
- The baseline ratio check. On the development slice, mean naive count over mean |C*| is 6.0 (2,098 against 349), below the stated floor of 10. That rule set has 14 elements over 10 attributes, against 21 to 34 elements in Table 5, and the naive count is a product over attributes. The tolerance was not changed afterwards; the reproduction claim covers the ordering and exactness only.

## Limits

- Scope: one dataset (UCI Adult), 6 rule sets from the paper's generator, IS score with max aggregation, the single-element setting. The multi-element Algorithm 2, other datasets and other aggregations are not covered.
- The unit is the rule set; elements inside one rule set are not independent. The cohort of 6 is the smallest that clears the protocol's precision floor of 0.6 (lower bound 0.607), but that bound applies only when all 6 pass. With 5 of 6 passing, no claim is made about the generator's other configurations.
- Exactness is checked numerically on 164 elements. This study gives no proof that C_min is exact in general.
- The Section 5.2 and Figure 4a magnitudes (mean naive count 2.6M, mean |C*| 13.2K, ratio 197) are not claimed as reproduced; our rule sets have fewer elements.
- Scoring times are one run each (C* 0.02 to 0.74 s, C_min 0.02 to 0.54 s per rule set), not a timing study.
- Setup differs from the paper: Python 3.12.13 against 3.10, efficient-apriori 2.0.6, an Apple silicon laptop against a Windows i7, and data preparation reimplemented from the released generator. Dropping rows with '?' in occupation or workclass kept 9,422 of 10,000 and 1,879 of 2,000 sampled rows.
- The validator checks |C*|, |C_min| and the scores for internal consistency and recomputes the naive count, q, the median and the decision. It does not rebuild coalition sets from mined rules; the clean rerun covers that code path.
- The running example in Tables 2 and 3 reads differently under our setup. Taking R_S as the rules whose element set is exactly S, with weight |S|!(|E|-|S|-1)!/|E|!, the six elements score e1 = -0.53, e2 = 0.53, e3 = e4 = 3.45 and e5 = e6 = 4.67, where the paper prints -0.6, -0.05, -0.05, -0.05, 4.6 and 4.6. The Table 3 IS column equals support times lift without the square root (r1: 0.2 times 5.25 = 1.05). The authors' setup for the example may differ from our reading. It does not affect the C_min against C* comparison, which uses one utility and one weight function for both sets.

## Evidence checks

- Separately implemented local validation (validate/validate_extension.py, standard library only, no import of the producer code): 125 of 125 checks passed and 15 of 15 planted corruptions were rejected. It recomputed the same 6 q values, the median 0.149 and the decision.
- Clean rerun from the locked environment: 1,132 fields matched with 0 differences, and 24 timing fields were excluded. Of 328 scores, 10 are bit-identical and the largest relative gap is 5.7e-14 against the 1e-9 tolerance, so the rerun matched within tolerance, not bit for bit. Counts, q and the decision matched exactly.

## Unrun

- The 4 held-out generator configurations (bins 5; sample 5,000; lift 0.1; lift 0.15). They sit outside the sealed cohort, and running them needs an amendment.
- A rerun of the baseline development slice (scripts/run_baseline.py, outside the seal).
- The multi-element Algorithm 2, other datasets, other aggregations and any timing study.
- A general proof that C_min is exact.
