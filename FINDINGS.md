# Findings

Paper: Low Rank Learning for Offline Query Optimization (LimeQO), SIGMOD 2025, arXiv 2504.06399v1. Code: github.com/zixy17/LimeQO at d560b2fe (MIT). All runs replay the released latency matrices; no database was run.

## Primary result

Question: does ranking rows by predicted absolute saving in seconds, instead of the paper's ratio score (Eq. 6), lower CEB total workload latency at the 0.5x exploration budget?

It does not. Over 26 seeds per arm (seeds 1000 to 1025), mean CEB total latency at the 0.5x budget is 5181.3 s (1.439 h) with the paper's ratio score and 5438.0 s (1.511 h) with the absolute score. The absolute score is worse by 256.8 s, 95% interval [212.2, 301.3] s. The whole interval lies above the sealed 108 s margin, so the result is resolved: the ratio score wins. Evidence label: actual local execution.

The control is the paper's own ratio score, run on the same 26 seeds in the same code. Our ratio arm agrees with the paper: in the baseline, 3 seeds gave 1.424 h, 1.418 h and 1.391 h at 0.5x (mean 1.411 h), against 1.441 h for the authors' 20 released runs and 1.45 h in the paper. At the same budget, released Greedy runs reach 1.642 h and released Random runs 2.238 h.

## Secondary results

All 26 vs 26 seeds, absolute minus ratio:

- CEB 0.25x: +134.3 s, 95% interval [46.3, 222.2] s. Inconclusive, because the interval crosses the 108 s margin.
- CEB 1.0x: +181.1 s, [148.0, 214.2] s. Ratio better.
- JOB 1.0x: +2.3 s, [-10.0, 14.5] s. Tie. (JOB 0.25x and 0.5x are too coarse to read, as stated before the run.)

## Mechanism

Up to the 0.5x budget on CEB, the absolute score picked longer rows (mean picked-row latency 49.8 s vs 35.2 s for ratio) and its model timeout rate was lower (0.610 vs 0.706). Picking longer rows did not lower total latency. Non-finite prediction steps were 0.0 in both arms. The picked-row latency is the mean of per-step means; a picks-weighted mean gives 43.7 s vs 26.5 s, same direction. That averaging rule was chosen after a validation mismatch, so it is a disclosed definition, not a pre-registered one.

## What failed

The hypothesis failed. It needed the upper bound of the 0.5x interval below -108 s; the measured interval is [212.2, 301.3] s. 104 of 104 runs finished, with no crashes and no protocol amendment.

## Checks

- Separately implemented local validation: a standard-library script recomputed every endpoint from the per-run files and matched to 1e-6 (12 of 12 checks), and rejected 6 of 6 planted corruptions.
- Clean rerun: 104 of 104 runs repeated with bytecode caches off; step lists were bit-identical.
- Protocol, runners, tests and lockfile were sealed before the extension ran; 8 of 8 sealed files were unchanged at run time.

## Limits

- Replay of latencies measured once by the authors on one machine (AMD Ryzen 5 3600, PostgreSQL 16.1, 49 hint sets). No new query was executed.
- Two workloads only (CEB, 3133 queries; JOB). Stack, DSB and LimeQO+ were not tested.
- One alternative score was tried. Other scores, such as a ratio with a latency floor, were not.
- The rerun used the same machine and the same BLAS. Behavior on another machine is untested.
- numpy printed overflow warnings in the ALS products during the baseline; the extension counted non-finite predictions per step and found none.
- No search for later work on the ranking score (quick depth).

## Unrun

- Stack and DSB workloads, LimeQO+, plan-tree hint grouping: out of scope.
- A rerun on a second machine or BLAS build.
- Any alternative ranking score beyond the absolute saving.
