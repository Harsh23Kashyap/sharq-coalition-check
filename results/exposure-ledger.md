# Exposure ledger

What was seen before the seal, 2026-12-02.

| When | What | Data touched | Outcome seen |
|---|---|---|---|
| Reading | Paper Figure 4a, Table 5, Sections 3.1 and 5.2 | none | reported counts |
| Baseline 1 (private) | released code and our C* on the first 2,000 of 71,390 released rules | released Adult rule set | C* sets, scores, removed share 23.9% |
| Baseline 2 | `scripts/run_baseline.py`, configuration bins 4, sample 10,000, support 0.2, lift 0.05 | 10,000 Adult rows drawn with seed 1 | counts, scores, removed share 25.6% |
| Power check | `scripts/power_check.py` on the baseline 2 output | none new | cohort size 6 |

Not run before the seal: any of the 6 cohort configurations and the 4 held-out configurations (bins 5; sample 5,000; lift 0.1; lift 0.15).

Overlap: five of the six cohort configurations use the same 10,000 rows as the development slice (seed 1), with different mining parameters. The rule set, not the row, is the unit of analysis, and no cohort rule set was mined before the seal.
