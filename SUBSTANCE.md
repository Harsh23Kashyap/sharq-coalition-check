# Substance

## What an expert learns

On 6 UCI Adult rule sets, SHARQ over the smaller set C_min matched SHARQ* over C* within 1.82e-16 on 164 of 164 elements while holding 9.7% to 31.3% fewer coalitions per element, which missed the registered 10% target on 1 of 6 rule sets (bins 3, 0.0970), so the sealed decision is inconclusive.

## Strongest objection

The saving is a constant factor. C_min removes at most 31.3% of C* coalitions per element on these rule sets, while C* is already 32.2 to 99.0 times smaller than the naive count on the 5 rule sets with 21 or more elements, so C_min does not change the paper's complexity argument. The evidence also has narrow scope: one dataset, IS score with max aggregation, the single-element setting, and a numerical check on 164 elements with no general proof of exactness. The scoring times (C* 0.02 to 0.74 s per rule set, one run each) are too short to show any practical speedup.

## Auditor verdict

Accept, not thin. The hypothesis was sealed before the runs, and the inconclusive outcome (1 of 6 rule sets below the 10% target) is reported as inconclusive. Exactness held on 164 of 164 elements, a separate validator passed 125 of 125 checks, and a clean rerun matched within tolerance. The baseline adds a released-output replay with C* sets equal on 12 of 12 attributes. The objection above stands: the saving is a constant factor, so the package should be shown as a small exactness and counting check, not as a speedup. Deployment waits for Harsh's review because sensitive_finding is true.
