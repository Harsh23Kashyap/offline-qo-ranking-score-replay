# Unslop review

Method: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (signs list and nine passes). Screens judged from the QA screenshots: desktop home at 1440 px, tablet at 200% text, phone at 250% text, and the bench step after choosing JOB seed 1007. Three images opened.

## Direction

- Product: a replay study that tells a database researcher whether LimeQO's ratio ranking score matters, and lets them open one real run.
- Character: exact, patient, a little warm.
- World: an overnight benchmark log and a brass stopwatch.
- Moment: the one step chart of total latency against exploration time for a chosen seed.
- Signature: budget ticks (0.25x, 0.5x, 1.0x) under the chart, reused as the compare buttons.

## Audit, first QA screenshots

| Sign | Where | Fix |
|---|---|---|
| Hyphen breaks inside body words ("abso-lute", "matri-ces") from the starter's `hyphens: auto` | every paragraph at 1440 px and 250% text | `hyphens: manual` on body text |
| Big empty band to the right of the paper and extension text on desktop | sections below the first screen | paper half and our half side by side on wide screens, stacking under 60rem |
| Chart filled the full page width and dwarfed the evidence | seed bench at 1440 px | chart and evidence panel side by side, stacking on narrow screens |
| Saved reading (seed 1000, +578.5 s) could read as the headline effect | first-screen card | note now says it is one seed of 26 and points to the cohort mean |
| Ellipsis after a truncated hash | evidence panel | label says "first 12 hex" instead |

Signs checked and absent: hue gradients, gradient text, glows, coloured shadows, blobs, emoji, sparkle badges, uppercase tracked labels, weights above 500, italic emphasis, exclamation marks, trailing periods on labels, looping or entrance motion, `transition-all`, hover scale. One accent (brass) appears on the primary action, the selected tick and the ratio series only; the absolute series is graphite and dashed so it also reads without colour.

## Not changed

- The first screen keeps a duplicate of the primary result that the extension section restates; the first screen must carry the finding and the section must carry it under its own setting heading.
- Full-page screenshots show one repeated paragraph band near a tile seam; the built HTML holds each paragraph once (checked with grep), so this is a capture artefact.

## After

QA reran after the fixes and passed (see `qa/qa-report.json`; the first report is in `qa/history/`). Template check: the headline, the chart and the budget ticks name LimeQO, CEB and exploration budgets, so the screen would not fit another study by swapping the name.
