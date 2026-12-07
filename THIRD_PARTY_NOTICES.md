# Third-party notices

## Interface review guidance

- Unslop by Damir Sokolovsky (https://github.com/heydamir/unslop, https://heydamir.design/unslop), licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), read at commit 620163e. The site's design pass and `website/UNSLOP_REVIEW.md` follow its `skills/unslop/SKILL.md` and `skills/unslop/references/signs.md`. No Unslop text, image or code is copied into this package; the review restates the checks in our own words.

## Site build tools

- Vite (MIT license) and TypeScript (Apache License 2.0) are development dependencies declared in `website/package.json`, with exact versions in `website/package-lock.json`. They build `website/dist/`; neither is vendored into the package.

## Python packages

- efficient-apriori 2.0.6 (MIT license), installed from PyPI into `environment/` by uv; not vendored.
- numpy, pandas and scipy (BSD 3-Clause licenses) and pytest (MIT license), installed the same way; versions in `environment/uv.lock`.

## Not copied

- The authors' SHARQ code (https://github.com/analysis-bots/SHARQ, commit 3b45488) has no license file. It was used only inside `private/` for a local replay of released outputs, and no part of it is copied into public files; `src/` is a separate reimplementation.
