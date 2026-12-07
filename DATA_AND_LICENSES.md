# Data and licenses

## Data
- UCI Adult, Barry Becker and Ronny Kohavi, https://archive.ics.uci.edu/dataset/2/adult, DOI https://doi.org/10.24432/C5XW20, license CC BY 4.0. Downloaded from https://archive.ics.uci.edu/static/public/2/adult.zip on 2026-12-02. sha256: adult.zip 7537312dd56c2b98035880805ce99e68183a30ee468aa5329d6df0fbb3cc21bb, adult.data 5b00264637dbfec36bdeaab5676b0b309ff9eb788d63554ca0a249491c86603d, adult.test a2a9044bc167a35b2361efbabec64e89d69ce82d9790d2980119aac5fd7e9c05. The raw files are not in this package; download them as README.md describes.
- `results/` holds outputs derived from UCI Adult (rule counts, per-element coalition counts and scores), shared under the same CC BY 4.0 terms with credit to the dataset authors.

## Paper
- arXiv 2412.18522v1, https://arxiv.org/abs/2412.18522v1, license CC BY 4.0. The PDF is not in this package. Equations and reported numbers are cited by section, table and figure.
- Published version: Proceedings of the ACM on Management of Data (SIGMOD 2025), https://doi.org/10.1145/3709726.

## Code and outputs we did not copy
- The authors' SHARQ code, https://github.com/analysis-bots/SHARQ at commit 3b454880473a0a39a412e961e72f143d13afc0db, and its released rule set `Rules/example_adult.csv`, have no license file. Neither is in the public files. They were read only in a private folder for the released-output replay.

## Our code and text
- MIT license (LICENSE): `src/`, `scripts/`, `tests/`, `validate/`, `website/` sources and the Markdown files.

## Dependencies
- Python: efficient-apriori 2.0.6 (MIT), numpy, pandas and scipy (BSD 3-Clause), pytest (MIT); exact versions in `environment/uv.lock`.
- Site build: Vite (MIT) and TypeScript (Apache License 2.0); exact versions in `website/package-lock.json`.
- Credits and notices: THIRD_PARTY_NOTICES.md.
