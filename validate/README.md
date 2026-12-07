# validate

- `validate_extension.py [output]`: standard library only, and it does not import `src/` or `scripts/`. It recomputes the naive count, q, the median and the decision from the saved per-element arrays, checks counts, receipts, the Adult file hashes and the seal, and runs 15 planted corruptions that must be rejected. It writes `results/<output>` (default `extension-validation.json`) with exclusive create; an absolute path also works.
- `compare_rerun.py`: compares the clean rerun copy at `private/rerun-1` with the first run by the PROTOCOL.md tolerance (scores within 1e-9 relative, other fields exact, timings excluded) and writes `results/rerun.json` with exclusive create.
