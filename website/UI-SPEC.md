# UI spec: SHARQ coalition study site

Written before any markup. The site is a static Vite build in `website/`, rendered from `public/data.json`, which `build/project_data.py` writes from claims.json and the validated results only.

## Audience and job

Readers are database and explainability researchers, the paper's authors among them, plus admissions readers who are not specialists. The one job: show what SHARQ set out to do and what we reproduced, then let a visitor pick one of the 6 sealed UCI Adult rule sets, see the claim records behind its numbers, compare it with a second rule set and download a case record that a bundled checker accepts.

## Direction

- Product: an independent check of SHARQ's coalition pruning, and a smaller coalition set tested against it, for readers who want the evidence behind each number.
- Character: exact, patient, ledger-like.
- World: rule listings printed from a relational table. Association rule mining produces long listings (the authors released 71,390 Adult rules), and the natural reading surface for a listing is continuous-form printout paper with pale green bands.
- Moment: the removed-share chart inside the inspector, where the selected rule set's bar carries the jade accent and the 0.10 target line crosses every row.
- Signature: green-bar banding. Listings, the case list and the evidence rows are banded in threes in pale green, and the selected row gets a jade highlighter rule on its left edge. It appears in those three places and nowhere else.

## Type pairing

- Trebuchet MS for headings and text (system font on macOS and Windows; fallback `"Trebuchet MS", "Segoe UI", system-ui, sans-serif`). A 1990s humanist sans that matches the era of the Adult census extract without imitating a typewriter.
- Andale Mono for elements such as `education=Bachelors`, rule set keys, file pointers and figures (fallback `"Andale Mono", Menlo, Consolas, monospace`), with `tabular-nums`.
- Weights 400 and 600 only. Sizes in rem on a 1.25 scale from 1rem body: 0.875, 1, 1.25, 1.563, 2.441 (h1 drops to 1.5rem on phones). Body line height 1.5, headings 1.2, measure capped at 68ch.

## Palette with contrast

Neutrals are tinted toward the printout's green; one accent, jade `#00a078`, claimed in the design registry. Every pair is declared in `palette.json` and checked by `prt contrast` (all 28 pairs pass).

| Role | Light | Dark | Contrast |
|---|---|---|---|
| Paper (page) | `#fafbf7` | `#141916` | |
| Green bar (band) | `#e7efe3` | `#1d2820` | |
| Ink (primary text) | `#1c2420` | `#e5ebe6` | 15.28 and 14.71 on paper |
| Secondary text | `#46524b` | `#b9c3bc` | 7.87 and 9.82 on paper |
| Muted text | `#56625b` | `#9ba69f` | 5.42 and 6.06 on the band (lowest) |
| Link ink | `#00684f` | `#5fd6ae` | 5.77 and 8.51 on the band (lowest) |
| Jade accent fill, text on it | `#00a078` with ink | `#2cc495` with paper | 4.76 and 7.99; as a bar on paper 3.21 and 7.99 (UI, needs 3) |
| Neutral bars and control borders | `#717d76` | `#84908a` | 4.13 and 5.37 on paper (UI, needs 3) |

The accent marks the selected rule set (bar, row rule, radio) and the primary action. The compared rule set is drawn in ink with a hatched fill, so selection and comparison never rely on colour alone. No gradients, glows or coloured shadows; borders are hairlines of ink at about 12% opacity.

## Spacing

4px grid. Steps: 4, 8, 12, 16, 20, 24, 32, 48. Spacing is set in px and type in rem, so at 200% and 250% text the words get the width instead of the margins. Rows in listings are one height (at least 44px for selectable rows) with 0 gap, since the banding separates them. Cards pad 20; page edges 16 on phones, 32 elsewhere. Space inside a group is smaller than the space between groups.

## Layout archetype

Rule printout split. First screen on desktop: a 7 to 5 split, with the question, what the paper showed, our finding with its denominator, the control result and one action on the left, and one saved rule set printed as a banded listing on the right. Below it, disclosures in reading order: the paper, our reproduction, our extension, the application, evidence checks, methods and limits, sources and licenses. Only the application is open by default, which keeps the default page under about 14,600 px tall at 250% text on a phone (one full-page capture tiles past 16,384 px). Under 60rem width, or at 200% and 250% text, everything stacks into one column in reading order; label and value pairs use `.pair-list` so they stack rather than squeeze.

```
| Question (h1)                        | Saved rule set       |
| What the paper showed (reported)     |  green-bar listing   |
| Our finding: 164 of 164, 5 of 6      |  556 / 449 / 0.193   |
| Control: SHARQ* over C*              |                      |
| [Inspect the 6 rule sets]            |                      |
--------------------------------------------------------------
> The paper  > Reproduction  > Extension  > Application (open)
```

## Signature visualisation drawn from the research object

The one measured chart: removed share q = 1 - mean |C_min| / mean |C*| for the 6 rule sets, as horizontal bars on a banded listing with one vertical 0.10 target line. Bars are HTML elements sized by a CSS variable, so labels reflow at 250% text instead of shrinking as SVG text would. The only numbers on it are the six q values and the 0.10 target, all from claim C2 and C1. Each row is also a sentence for screen readers ("bins 3: 0.0970, below the 0.10 target"); the bars are `aria-hidden`.

## Control states

- Case rows: radio inputs in a fieldset; default, hover (band step), keyboard focus (3px ink outline, offset 2px), checked (jade rule and jade radio via `accent-color`). On phones a row shows the title, the target flag and q; the full configuration is in the selected rule set's details.
- Claim records: a nested disclosure under the selected rule set, closed by default, banded in threes.
- Compare select: default, focus ring, and an option list that excludes nothing (comparing a rule set with itself shows a note).
- Buttons: primary (ink fill, paper text), secondary (hairline border); hover is a surface step, press is a 1px downward shift, disabled at 55% opacity with `aria-disabled`.
- Loading: `aria-busy` status line. Error: plain explanation and a Retry button. Storage: preferences read and written in try/catch, defaults when denied or corrupt.

## Motion

One finite, user-started playback: "Step through the 6 rule sets" selects each rule set in turn every 1.6 s, then stops. Pause is always available, the playback pauses when the tab is hidden, and under reduced motion the Play button is hidden and the list is stepped by hand. Transitions only on colour, background and transform, 120 ms ease-out. No entrance animation, no scroll reveals, no looping motion.

## Copy tone

Plain and specific, sentence case, no exclamation marks, no trailing periods on labels. Every number carries its denominator and its setting, every number comes from claims.json display values, and each claim sits under a heading that names the condition it describes. The paper's reported magnitudes are labelled as reported and not reproduced. The running example difference sits in Methods and limits, framed as a difference in setup.

## References used and the decision each informed

1. Paper Section 5.2 and Figure 4a (arXiv 2412.18522v1): per-rule-set coalition counts against a reference. Decision: one chart of per-rule-set values against a single reference line, drawn as the removed share rather than raw counts, since raw per-rule-set counts are not all in claims.json.
2. Unslop SKILL.md and references/signs.md (Damir Sokolovsky, CC BY 4.0, commit 620163e): quiet chrome, one accent used rarely, sentence-case labels, no gradient or glow, the template check. Decision: green-tinted neutrals, jade on the selection and primary action only, and a signature taken from the product's own world.
3. /ui SKILL.md design thinking and self-check: token plan before code, avoid the five default looks (cream with serif and terracotta, near-black with one acid accent, broadsheet hairlines, the SaaS card kit, template chrome). Decision: a humanist sans with a terminal mono instead of a serif pairing, and a banded listing instead of cards. The skill's floating toolbar, edit bar and custom cursor are not used: this is a research site under the package standard, where the first tab stop must be the skip link and the native pointer stays.
4. PACKAGE_STANDARD.md website section and the site starter: first-screen contents, disclosures, loading, Retry, storage safety, provenance export and the 404 page. Decision: the page structure and the export record format.
5. Continuous-form printout paper with green bands, read as an object from the world of rule listings. Decision: the banding in threes and the highlighter rule on the selected row.
