# src

`sharq_coalitions.py` builds the coalition sets C* and C_min for one attribute, counts the naive product, and computes exact SHARQ scores with the weights |S|!(|E|-|S|-1)!/|E|!. It is reimplemented from the equations of arXiv 2412.18522v1 (Sections 2.2 and 3.1); no released code is copied.

The file is sealed in `results/freeze.json`. Editing it breaks `prt check-seal`, and `scripts/run_extension.py` checks the seal before it runs.
