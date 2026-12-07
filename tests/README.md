# tests

- `test_coalitions.py`: the running example of arXiv 2412.18522v1 (Tables 2 and 3) under our reading, and the C_min exactness argument.
- `test_runner_guard.py`: the extension runner checks the seal and never overwrites an output.

Run from the package folder: `environment/.venv/bin/python -m pytest -q tests` (16 tests passed on 2 Dec). Both files are sealed in `results/freeze.json`.
