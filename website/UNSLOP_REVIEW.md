# Unslop review

Method: the Unslop skill (`skills/unslop/SKILL.md` and `skills/unslop/references/signs.md`, Damir Sokolovsky, CC BY 4.0, commit 620163e) applied to rendered QA screenshots on 2026-12-02. Three screenshots were opened, the stage limit: `desktop-home.png` from QA run 1 (cropped to the first screen and the inspector), then `tablet-text-200.png` and `phone-text-250.png` from QA run 2, each as a contact sheet of the full page.

## Direction

- Product: an independent check of SHARQ's coalition pruning, and a smaller coalition set tested against it, for readers who want the evidence behind each number.
- Character: exact, patient, ledger-like.
- World: rule listings printed from a relational table, read on continuous-form paper with pale green bands.
- Moment: the removed-share chart in the inspector, with the selected rule set's bar in jade and the 0.10 target line across every row.
- Signature: green-bar banding in threes on the saved rule set, the case list and the claim records, with a jade rule on the selected row.

## Signs found and fixes

| Sign | Where | Fix |
|---|---|---|
| Rows in one list with different shapes | Inspector case list, desktop: the target flag wrapped under the radio in some rows | Title and flag grouped in one block, configuration and q beside it; on phones the row shows title, flag and q |
| Automatic hyphenation inside code | Inspector intro split `check_export.py` across lines; prose split words such as "relative" | `hyphens: manual` on code and mono text; the intro now names "a bundled checker" |
| Mono used for a word value | Saved rule set card set "actual local execution" like a figure | Row removed; the evidence label moved into the card's note |
| Verbless fragments in copy | Control line, setup differences, scope, not run | Rewritten as full sentences in the humanizer pass, facts and numbers unchanged |
| A control that ignored `hidden` | Play button stayed visible under reduced motion because `.button` set `display: inline-flex` (QA run 1) | `[hidden] { display: none !important; }` |
| Sideways scroll at 250% text | Rule set fieldset kept its min-content width, 626 px page on a 390 px phone (QA run 1) | `min-width: 0` on the fieldset and both inspector columns, flex bases capped at 100% |
| Enlarged-text captures that repeat | At 250% text the default page was 62,708 px tall on a phone, so the full-page capture tiled past 16,384 px and showed the first screen 4 times; the tablet 200% capture repeated too (QA run 2) | Only the application open by default, claim records in a nested disclosure, spacing in px instead of rem, a shorter first screen; measured default heights are now 7,138 px (tablet, 200%) and 14,615 px (phone, 250%) |
| A visually hidden status read as a squeezed column | The loaded status, clipped to 1 px, failed QA's narrow-column check (QA run 3) | Kept visible as a quiet muted line |

Checked and not found: hue gradients, gradient text, glows, coloured shadows, colour blobs, neon borders, emoji, icon sets in several sizes, uppercase tracked labels, weights above 600, italic emphasis, negative tracking on small text, exclamation marks, a greeting headline, hype words, trailing periods on labels and buttons, badges, pills everywhere, rainbow bars, stat cards with sparklines, looping or bouncy motion, `transition-all`, scroll reveals and parallax.

## Passes

- Spacing: a 4px grid in px; rows at least 44 px; card padding 20; page edges 16 on phones and 32 elsewhere.
- Colour: one green-tinted neutral ramp with three text roles; jade only on the selected row, the selected bar, the checked radio and the saved card's q row; primary buttons in ink. All 28 declared pairs pass `prt contrast`.
- Icons: none; the disclosure markers are the browser's own.
- Copy: sentence case, no periods on labels, every number from claims.json display values or the 3 structural entries in `claims-allow.txt`, and each heading names the setting of the claims under it.
- Type: Trebuchet MS for text, Andale Mono for elements, file pointers and figures with tabular numbers; weights 400 and 600.
- Layout: a 7 to 5 split on desktop with the saved rule set beside the question; one column below 60rem.
- Details: control radius 8, card radius 12, hairlines at about 12% ink; the compared bar is hatched ink so selection does not rely on colour alone.
- Visuals: the measured chart is the only visual; no generated images.
- Motion: one user-started, finite playback that pauses on hidden tabs and is hidden under reduced motion; 120 ms colour and transform transitions.

## Template check

With another product's name swapped in, the banded rule listing, the coalition counts and the claim records would not fit, so the screen stays tied to this study.

## Left as is

- The disclosure markers are the native triangles.
- On desktop the saved rule set card is centred against a taller text column, which leaves space under the card.
- The screenshots after the last fixes were not opened (the limit is 3). They are covered by QA's overflow and narrow-column checks and by their pixel heights, which are below the 16,384 px capture limit.
