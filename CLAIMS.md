# Claims

Every sentence and number for the site or the email. Evidence pointers are package-relative; labels follow the package standard.

## C1

Over 26 seeds per arm, mean CEB total latency at the 0.5x budget is 5181.3 s (1.439 h) with the paper's ratio score and 5438.0 s (1.511 h) with the absolute score.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/ceb/at_0.5/mean_ratio_s, results/extension-analysis.json#/ceb/at_0.5/mean_absolute_s, results/extension-analysis.json#/ceb/at_0.5/n_a
- Display values: 26, 0.5, 5181.3, 1.439, 5438.0, 1.511

## C2

The absolute score is worse by 256.8 s, 95% interval [212.2, 301.3] s, entirely above the sealed 108 s margin.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/ceb/at_0.5/diff_s, results/extension-analysis.json#/ceb/at_0.5/lo_s, results/extension-analysis.json#/ceb/at_0.5/hi_s, results/power-check.json#/extension_cohort/precision_floor_ci_halfwidth_s
- Display values: 256.8, 95, 212.2, 301.3, 108

## C3

Our ratio arm matches the paper: 3 baseline seeds gave 1.424 h, 1.418 h and 1.391 h at 0.5x (mean 1.411 h), against 1.441 h for the authors' 20 released runs and 1.45 h in the paper.

- Label: actual local execution
- Evidence: results/baseline/summary.json#/ours_ratio, results/baseline/summary.json#/released/limeqo/at_0.5, BASELINE_FIDELITY.md
- Display values: 3, 1.424, 1.418, 1.391, 0.5, 1.411, 1.441, 20, 1.45

## C4

At the same budget, released Greedy runs reach 1.642 h and released Random runs 2.238 h.

- Label: released-output replay
- Evidence: results/baseline/summary.json#/released/greedy/at_0.5, results/baseline/summary.json#/released/random/at_0.5, BASELINE_FIDELITY.md
- Display values: 1.642, 2.238

## C5

CEB 0.25x: +134.3 s, 95% interval [46.3, 222.2] s, inconclusive.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/ceb/at_0.25
- Display values: 0.25, 134.3, 95, 46.3, 222.2

## C6

CEB 1.0x: +181.1 s, [148.0, 214.2] s, ratio better.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/ceb/at_1.0
- Display values: 1.0, 181.1, 148.0, 214.2

## C7

JOB 1.0x: +2.3 s, [-10.0, 14.5] s, tie.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/job/at_1.0
- Display values: 1.0, 2.3, -10.0, 14.5

## C8

Up to the 0.5x budget on CEB, the absolute score picked longer rows (mean picked-row latency 49.8 s vs 35.2 s) and its model timeout rate was lower (0.610 vs 0.706).

- Label: actual local execution
- Evidence: results/extension-analysis.json#/ceb/mechanism/absolute/mean_picked_row_latency_s, results/extension-analysis.json#/ceb/mechanism/ratio/mean_picked_row_latency_s, results/extension-analysis.json#/ceb/mechanism/absolute/model_timeout_rate, results/extension-analysis.json#/ceb/mechanism/ratio/model_timeout_rate
- Display values: 0.5, 49.8, 35.2, 0.610, 0.706

## C9

A picks-weighted mean gives 43.7 s vs 26.5 s, same direction.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/notes
- Display values: 43.7, 26.5

## C10

Non-finite prediction steps were 0.0 in both arms.

- Label: actual local execution
- Evidence: results/extension-analysis.json#/ceb/mechanism/ratio/nonfinite_step_fraction, results/extension-analysis.json#/ceb/mechanism/absolute/nonfinite_step_fraction
- Display values: 0.0

## C11

104 of 104 runs finished, with no crashes and no protocol amendment.

- Label: actual local execution
- Evidence: results/extension-run.json#/failures, results/extension-run.json#/receipts
- Display values: 104

## C12

A standard-library script recomputed every endpoint from the per-run files and matched to 1e-6 (12 of 12 checks), and rejected 6 of 6 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 1e-6, 12, 6

## C13

104 of 104 runs repeated with bytecode caches off; step lists were bit-identical.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/runs_compared
- Display values: 104

## C14

Protocol, runners, tests and lockfile were sealed before the extension ran; 8 of 8 sealed files were unchanged at run time.

- Label: locally frozen
- Evidence: results/freeze.json#/files
- Display values: 8

## C15

Latencies were measured once by the authors on one machine (AMD Ryzen 5 3600, PostgreSQL 16.1, 49 hint sets); CEB has 3133 queries.

- Label: released-output replay
- Evidence: SOURCES.md, GAP.md
- Display values: 5, 3600, 16.1, 49, 3133

## C16

Stack and DSB workloads, LimeQO+, a second-machine rerun and other ranking scores are unrun.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: none
