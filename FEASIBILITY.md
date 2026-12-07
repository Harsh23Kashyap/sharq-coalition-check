# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, Darwin 25.6.0). Every command below was run here.

## Tools
- uv 0.11.31, CPython 3.12.13 (uv-managed).
- Pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (14 packages): efficient-apriori 2.0.6, numpy 2.3.5, pandas 2.3.3, scipy 1.16.3, pytest 9.0.1. scipy is used only by the private replay of the released code.

## Install commands used
```
cd environment
UV_CACHE_DIR=<repo>/cache/uv uv lock --python 3.12
UV_CACHE_DIR=<repo>/cache/uv UV_PROJECT_ENVIRONMENT=<package>/environment/.venv uv sync --frozen --python 3.12
```

## Pinned inputs
- UCI Adult, https://archive.ics.uci.edu/static/public/2/adult.zip, CC BY 4.0, stored in the shared cache at `cache/datasets/uci-adult/`. sha256: adult.zip 7537312dd56c2b98035880805ce99e68183a30ee468aa5329d6df0fbb3cc21bb, adult.data 5b00264637dbfec36bdeaab5676b0b309ff9eb788d63554ca0a249491c86603d, adult.test a2a9044bc167a35b2361efbabec64e89d69ce82d9790d2980119aac5fd7e9c05. 32,561 plus 16,281 rows, 48,842 in total.
- Released rule set `Rules/example_adult.csv` from https://github.com/analysis-bots/SHARQ at commit 3b454880473a0a39a412e961e72f143d13afc0db, sha256 5e4cf2fba31fc7a2948814b8e373d755fa81106db2f3bd539a8a96a6eb256736, 71,390 rules. No license, so it is read only by `private/check_released_cstar.py`.
- Paper PDF arXiv 2412.18522v1, sha256 affe12e496655f9707f7f84e89f621ae936f57b736ff097755e5af2ad6532d85.

## Preflight
- `environment/.venv/bin/python -m pytest -q tests`: 16 passed in 1.68 s.
- Development-slice baseline: 2.05 s wall clock (1.02 s inside the script), 2,690 rules.
- Private replay on 2,000 released rules: 1.68 s inside the script, 34.69 s wall clock including imports and the heavy-job lock.
- Not measured: mining time at support 0.05 on 10,000 rows, where Table 5 reports up to 471,474 Adult rules. The protocol caps each configuration at 3,600 s.
