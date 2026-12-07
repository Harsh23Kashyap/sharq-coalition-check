# Website

Static site for this study, built with Vite from `index.html` and `src/`. It shows the paper's method and reported result, our reproduction and extension, and a rule set inspector with a provenance export.

- `npm ci` installs the pinned build tools from `package-lock.json`.
- `npm run build` writes `public/data.json` from claims.json and the validated results (`build/project_data.py` stops if a validation did not pass or an input hash changed), then builds `dist/`.
- `npm run check` compares every field of `dist/data.json` back to claims.json and `results/` (`build/check_projection.py`).
- `python3 website/tools/check_export.py <case-record.json>`, run from the package folder, checks a downloaded case record: data hash, claim ids, evidence file hashes, and each q recomputed from the per-element counts.
- `npm run preview` serves `dist/` on 127.0.0.1. `SITE_BASE` sets the base path at build time (default `./`).

Design decisions are in `UI-SPEC.md`, declared colour pairs in `palette.json`, the QA runner settings in `qa.config.json`, and the interface review in `UNSLOP_REVIEW.md`.
