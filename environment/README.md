# Environment

Setup on a fresh machine (macOS or Linux, no Docker):

1. Install uv (https://docs.astral.sh/uv/) and let it fetch CPython 3.12: `uv python install 3.12`.
2. From this folder: `uv sync --frozen --python 3.12`. This builds `.venv` from `uv.lock` (efficient-apriori 2.0.6, numpy 2.3.5, pandas 2.3.3, scipy 1.16.3, pytest 9.0.1).
3. Data: download https://archive.ics.uci.edu/static/public/2/adult.zip, unzip it into a folder, and check `shasum -a 256 adult.data adult.test` against FEASIBILITY.md. Point `ADULT_DIR` at that folder (the default is `../../cache/datasets/uci-adult` relative to the package).
4. The runners import the `prt` toolkit for seals and receipts; set `PRT_TOOLKIT` if it is not at `../../toolkit`.
5. Tests: `.venv/bin/python -m pytest -q ../tests`.
