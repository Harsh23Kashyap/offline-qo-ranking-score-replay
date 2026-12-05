# UI spec: LimeQO ranking-score study

## Audience and job

A database researcher (first reader: the paper's last author) and a graduate admissions reader. Job: in one screen, learn the question, the answer with its denominator, and whether our copy of LimeQO matches the paper; then open one real run and check it.

## Research object and visual direction

LimeQO spends a database's idle hours timing alternative plans for a fixed workload, then keeps the fastest plan found per query. The object is a stopwatch log: total workload latency falling as offline exploration time accumulates. The page reads like a timing sheet from an overnight run: warm paper neutrals, brass for the one series that leads (the paper's ratio score), graphite for our alternative, figures set in a monospace column.

- Character: exact, patient, a little warm.
- World: an overnight benchmark log and a brass stopwatch.
- Moment: the one measured chart, a step curve of total latency against exploration time for one seed, both scores on the same axes.
- Signature: budget ticks. The 0.25x, 0.5x and 1.0x exploration budgets (fractions of the default workload time) are drawn as stopwatch ticks under the curve and reused as the compare controls. They appear nowhere else.

## Type

System stacks, no web fonts. Headings: Iowan Old Style (Palatino, Georgia fallback) at weight 500. Text and labels: Avenir Next (Segoe UI, Helvetica Neue fallback) at 400 and 500. Figures: ui-monospace (Menlo) with tabular numerals. Scale in rem so 200% and 250% text grow everything: 0.8125, 0.875, 1, 1.25, 1.6, 2.25.

## Palette and contrast

All pairs are in `palette.json` and pass `prt contrast`. Light: page #f6f5f1, surface #fdfcf9, text #23211c (14.74:1), secondary #514d44, muted #646053, accent brass #6f5c0f (5.99:1 on page), absolute-score line #56606b. Dark (prefers-color-scheme): page #1c1b18, surface #25241f, text #ecebe6, accent #d6bc5c, absolute line #9aa6b2. Hairlines are the text colour at 10% opacity. Accent is used for the primary action, the selected budget tick and the ratio series only.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Cards pad 24, page edges 24 (16 on phones). Space inside a group is smaller than between groups.

## Layout archetype

Stopwatch log split. Desktop first screen: left column (question, finding, control result, one action); right column, one saved reading (CEB seed 1000 at the 0.5x budget, values loaded from the projected run files). Below: the paper half, our half, then the seed bench (one application view with the one chart), then disclosures. Phones and 200% text stack in reading order. `.pair-list` holds label and value facts; the chart sits in a named, focusable scroll region.

## Application: seed bench

Select a workload (CEB or JOB) and a seed (the 26 extension seeds). Pick a budget tick. The chart shows both scores for that seed; the evidence panel shows the step record each score had at the budget (total latency, model picks, model timeouts, mean picked-row latency), the source file names and their sha256 prefixes; the compare line gives absolute minus ratio in seconds. Export writes a JSON case file with provenance (package version, data sha256, claim ids, source file sha256); `tools/check_export.py` recomputes every value from `results/extension/` and rejects any mismatch.

## Control states

Selects and buttons are at least 44px, with a 3px accent focus ring offset 2px. The pressed budget tick has `aria-pressed="true"`, a surface step and an accent underline. Disabled: none. Loading: status line with `aria-busy`. Error: an explanation and a Retry button. Empty: not possible (every seed has a run file); a missing step reads "no step at this budget".

## Motion

One user-started replay draws the selected seed's curves step by step: finite (one pass over the recorded steps), pausable, stops when the tab is hidden. Under reduced motion the replay button is hidden and the full curve is drawn at once. Hover is a colour step only. No entrance animations.

## Copy tone

Plain statements with denominators, sentence case, no exclamation marks, no trailing periods on labels. Every claim sits under a heading that names its workload and budget. Prose numbers come from `claims.json` display values; bench values come from the validated per-run files.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), the signs list and nine passes: decided quiet chrome, one accent per chart and the "stat cards are numbers" rule for the saved reading.
2. The LimeQO paper's own Figure 5 (latency against exploration time): decided the chart form, a step curve with time on x and total latency on y, instead of bars.
3. The /ui skill's design-thinking and type rules: decided system font stacks with one display face and the weight cap of 500.
4. PostgreSQL `EXPLAIN ANALYZE` output, the timing lines operators read: decided monospace tabular figures for every measured value.
