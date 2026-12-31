# A smaller coalition set for SHARQ, tested on UCI Adult

[Study website](https://harsh23kashyap.github.io/sharq-coalition-check/)

An independent study of "SHARQ: Explainability Framework for Association Rules on Relational Data" (Hadar Ben-Efraim, Susan B. Davidson, Amit Somech; arXiv 2412.18522v1, SIGMOD 2025). We reimplemented the paper's exact coalition set, checked it against the released outputs, then tested one smaller coalition set on UCI Adult.

## Question

SHARQ gives each element of a rule set a Shapley-value score computed over a coalition set. For every rule without attr(e), the exact set C*(e, E) of Section 3.1 also keeps each of that rule's one-element-removed subsets. We tested a smaller set, C_min(attr(e)): the element sets of rules without attr(e), plus the element sets of rules with attr(e) after their element of attr(e) is removed. Does dropping the other coalitions change any score, and how many coalitions per element does it save?

## Finding

- The removed share q = 1 - mean |C_min| / mean |C*| reached the 0.10 target on 5 of 6 Adult rule sets: 0.193 (support 0.15), 0.167 (support 0.1), 0.130 (sample 2,000), 0.0970 (bins 3), 0.313 (lift 0.2) and 0.117 (bins 4, support 0.05, lift 0.05). The median is 0.149.
- Decision under the rule sealed before the runs: inconclusive. A supported result needed q of at least 0.10 on all 6 rule sets, and the bins 3 rule set missed at 0.0970.
- No score moved. Over 164 elements, SHARQ over C_min equals SHARQ over C* within 1.82e-16 (difference over max(1, |score|)), against a 1e-9 tolerance.
- Control: SHARQ* over C*, the paper's exact method, on the same rules. Mean |C*| per element ran from 556 to 6,496. The naive product count is above |C*| for 164 of 164 elements in 6 of 6 rule sets, and mean naive count over mean |C*| is at least 10 on 5 of 5 rule sets with 21 or more elements (32.2 to 99.0).

FINDINGS.md has the full account, and CLAIMS.md and claims.json give the evidence for every number.

## Reproduced, extended and measured

- Reproduced: on the first 2,000 of 71,390 released rules, our C* sets equal the released code's sets on 12 of 12 attributes; against the released scores, which use a Stirling approximation of the weights, our exact scores give Kendall tau 0.9964 over 34 elements and the same top 5. On a development slice (2,690 rules, 14 elements), SHARQ over C* matches full enumeration within 1.3e-15 on 14 of 14 elements.
- Not reproduced: the Section 5.2 and Figure 4a magnitudes (mean naive count 2.6M, mean |C*| 13.2K, ratio 197). On the development slice the ratio is 6.0, below the stated floor of 10; that rule set has 14 elements, against 21 to 34 in Table 5.
- Extended: C_min, sealed in PROTOCOL.md and results/freeze.json before any cohort run.
- Measured: |C*|, |C_min|, the naive count and both scores for every element of 6 rule sets, one run each.

## The website

`website/` builds a static site. The first screen gives the question, the paper's reported result (labelled as not reproduced), our finding and the control. Below it are the paper, the reproduction, the extension, evidence checks, methods and limits, and sources. The inspector lets a reader pick 1 of the 6 sealed rule sets, read the claim records that include it, compare it with a second one, see q against the 0.10 target, and download a case record that `website/tools/check_export.py` checks.

## How to run

All commands run from this folder unless a step says otherwise.

1. Environment: install uv, then `uv python install 3.12` and `cd environment && uv sync --frozen --python 3.12`. Details are in `environment/README.md`.
2. Data: download https://archive.ics.uci.edu/static/public/2/adult.zip, unzip it, and compare `shasum -a 256 adult.data adult.test` with FEASIBILITY.md. Set `ADULT_DIR` to that folder (default `../../cache/datasets/uci-adult`). Set `PRT_TOOLKIT` to the research toolkit if it is not at `../../toolkit`.
3. Tests: `environment/.venv/bin/python -m pytest -q tests` (16 tests).
4. Runs: `scripts/run_extension.py <index>` for index 0 to 5, then `scripts/analyze_extension.py`, as listed in PROTOCOL.md Methods. Outputs are opened with exclusive create, so a second run in place stops instead of overwriting; rerun in a fresh copy.
5. Validator: `python3 validate/validate_extension.py <output path>` recomputes q, the score differences and the decision from the saved per-element arrays, with the standard library only. It also checks the Adult file hashes, so it needs the data from step 2.
6. Rerun comparison: `python3 validate/compare_rerun.py` compares a clean rerun copy at `private/rerun-1` (not published) with the first run.
7. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` to serve `dist/` on 127.0.0.1. `SITE_BASE` sets the base path (default `./`).

## Evidence labels

- actual local execution: produced by the sealed code on this machine.
- released-output replay: our code against outputs released with the paper's code.
- authored diagnostic: a check we added after the runs, outside the sealed decision.
- locally frozen: fixed in PROTOCOL.md before the runs.
- separately implemented local validation: recomputed by `validate/validate_extension.py`, which does not import the producer code.
- clean rerun: repeated from the locked environment in a fresh copy.
- unrun: planned or reported, not run here.

## Limits

- One dataset (UCI Adult), 6 rule sets from the paper's generator, IS score with max aggregation, single elements. The multi-element Algorithm 2, other datasets and other aggregations are not covered.
- Exactness of C_min is checked numerically on 164 elements; there is no general proof.
- Scoring times are one run each (C* 0.02 to 0.74 s, C_min 0.02 to 0.54 s per rule set), not a timing study.
- Setup differs from the paper: Python 3.12.13 against 3.10, efficient-apriori 2.0.6, an Apple silicon laptop against a Windows i7, and data preparation reimplemented from the released generator.
- Unrun: the 4 held-out generator configurations, a rerun of the development slice baseline, and any timing study.

## Licenses and credits

- Our code and text: MIT license, see LICENSE.
- Paper: arXiv 2412.18522v1, CC BY 4.0. Data: UCI Adult by Barry Becker and Ronny Kohavi, CC BY 4.0, https://doi.org/10.24432/C5XW20. Details in DATA_AND_LICENSES.md.
- The authors' SHARQ code (https://github.com/analysis-bots/SHARQ) has no license file, so none of it is copied here; `src/` is a separate reimplementation from the paper's equations.
- Python packages, site build tools and the interface review guidance are credited in THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of "SHARQ: Explainability Framework for Association Rules on Relational Data"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
