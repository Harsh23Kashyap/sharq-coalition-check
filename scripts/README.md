# scripts

- `run_extension.py <index>`: one sealed cohort configuration (index 0 to 5 in PROTOCOL.md). Writes `results/extension/<config>.json` and appends to `results/extension/progress.jsonl`; it never overwrites an output.
- `analyze_extension.py`: the primary endpoint and decision from the 6 outputs, written to `results/extension-summary.json`.
- `with_receipt.py <receipt.json.gz> <inputs> -- <command>`: runs one command and keeps a gzip receipt with input hashes and the exit code.
- `run_baseline.py`: the development slice baseline (naive count against C*), outside the seal.
- `power_check.py`: the discriminating-power check behind `results/discriminating-power.json`, run once before the seal.
- `_common.py`: shared paths; reads `ADULT_DIR` and `PRT_TOOLKIT`.

`run_extension.py`, `analyze_extension.py`, `with_receipt.py` and `_common.py` are sealed in `results/freeze.json`.
