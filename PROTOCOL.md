# Protocol: ratio versus absolute row ranking in LimeQO

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`. Nothing in this protocol has been run on the evaluation cohort. Development runs before the seal are listed in `results/exposure-ledger.md`.

## Question

With the censored ALS model held fixed, does ranking rows by predicted absolute saving instead of predicted relative saving (paper Eq. 6) change CEB total workload latency at an offline exploration budget of half the default workload time?

## Hypothesis

The absolute policy lowers CEB total latency at the 0.5x budget, because the objective is a sum of seconds and absolute ranking spends early exploration on long queries. Mechanism check: up to the 0.5x budget, the absolute policy's model-picked rows have a higher mean current latency than the ratio policy's, and its model timeout rate stays within 0.10 of the ratio policy's. A higher picked-row latency with a timeout rate more than 0.10 above the ratio policy's, and no latency gain, points to ALS overestimating savings on long queries instead.

## Data

Released LimeQO latency matrices at commit d560b2fe7448f246d4cc7a7f8c5b20bebafc06b0: CEB 3133 x 49 (default 10587.7 s, optimal 3688.5 s) and JOB 113 x 49 (default 181.1 s, optimal 68.1 s), with `init_ceb_mask.npy` and `init_job_mask.npy`. sha256 values in FEASIBILITY.md. Latencies are the authors' medians of 5 runs on PostgreSQL 16.1; we replay them and measure nothing on a database.

## Evaluation cohort

Rule fixed now: seeds 1000 to 1025 (26 seeds) per policy per workload, every run to an exploration budget of 1.0x the default workload time. The development slice used before the seal was CEB seeds 0 to 2 and JOB seed 0, ratio policy only, plus the authors' 20 released runs. No evaluation seed and no absolute-policy run on a real workload has been seen.

Size: 26 per arm is the smallest that meets the precision floor (95% interval half-width of the difference at most 108 s, 0.03 h), assuming the ratio SD of 123.4 s from the 20 released runs and an absolute-policy SD of up to twice that (246.8 s): n = 1.96^2 x (123.4^2 + 246.8^2) / 108^2 = 25.6, rounded up (`results/power-check.json`).

## Methods

`src/limeqo_replay.py`, adapted from the MIT notebook `limeqo.ipynb`: censored ALS on log1p latencies, rank 5, lambda 0.2, 50 iterations; m = 8 new plans per step; timeout tolerance min(1 x current best, 15 x predicted latency); equal-latency hints count as one plan; random fill when the model gives fewer than 8 new plans. Exploration time = observed unique cells plus timeouts minus the default workload time (the convention that reproduces 1.45 h). The two arms differ only in `rank_rows`: ratio uses (current - predicted) / predicted, absolute uses current - predicted. Each run is one subprocess of `scripts/run_one.py` called by `scripts/run_extension.py` with a gzip receipt; `scripts/analyze.py` computes the endpoints.

## Control

The ratio policy, which is LimeQO as published, run with the same code, model, timeouts, m and seeds. It has the same information as the absolute policy at every step, so it is the strongest equally informed control. Greedy and Random are not rerun; their released numbers are context only.

## Primary endpoint

CEB total workload latency at an exploration budget of 0.5 x 10587.7 s = 5293.8 s, read as the last recorded step at or below the budget. Effect: mean(absolute) minus mean(ratio) in seconds. Numerical target for the hypothesis: the 95% interval upper bound below -108 s.

## Analysis plan

- Independent unit: one seeded run. Seeds are not paired across arms, because the RNG streams diverge after the first different pick; the two arms are analysed as independent samples.
- Clustering: none; each run uses the same fixed matrix, and the matrix is not resampled, so conclusions hold for CEB as released, not for other workloads.
- Minimum detectable effect and size: 26 per arm gives a 95% half-width of at most 108 s under the SD assumptions above; that half-width is the smallest effect the design resolves.
- Discordant-pair floor: not applicable (unpaired continuous endpoint).
- Equivalence margin for a tie: plus or minus 108 s.
- Method: Welch difference with a normal-approximation 95% interval (z = 1.96), `scripts/analyze.py`.
- Verdicts: "absolute better" if the upper bound is below -108 s; "ratio better" if the lower bound is above 108 s; "tie" if the whole interval sits within plus or minus 108 s; otherwise "inconclusive".
- Seeds: 1000 to 1025, set in `scripts/run_extension.py`.

## Secondary measures

- CEB total latency at 0.25x and 1.0x budgets, same method and verdict bands.
- JOB total latency at the 1.0x budget only; JOB records about 3 steps per run at m = 8 (development run), so 0.25x and 0.5x are reported but not interpreted.
- Mechanism: mean current latency of model-picked rows and model timeout rate, up to the 0.5x budget, per policy.
- Count of steps with non-finite ALS predictions (`nonfinite_pred`), per policy.
- Wall-clock seconds per run.

## Costs

About 9 s per CEB run on this laptop (development measurement), 52 CEB runs, about 8 minutes; JOB under 1 minute. CPU only, no network.

## Rerun tolerance

A clean rerun of the same seeds on the same lockfile must give bit-identical step lists (the replay is deterministic given the seed; checked by `tests/test_replay.py` on a toy matrix). On another machine or BLAS, each primary-endpoint mean may differ by at most 36 s (one third of the tie margin) and the verdict must not change.

## Failure handling

- A run that exits non-zero or times out (900 s) keeps its receipt and is listed in `results/extension-run.json`; the analysis uses the remaining runs and reports the count. If more than 2 of 26 runs fail in either CEB arm, the primary endpoint is reported as inconclusive.
- If more than 10% of steps up to the 0.5x budget have non-finite predictions in either arm, the primary result is reported with that flag and not interpreted as a mechanism result.
- Any correction goes in `AMENDMENT-<n>.md` with a new results directory; existing results are never overwritten.

## Validation scope

The analysis is checked against a separately written recomputation from the per-run JSON files in a later stage. The replay validates only the selection policy on recorded latencies; it says nothing about live PostgreSQL behaviour, other hint spaces, or workloads other than CEB and JOB.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The analysis: `./environment/.venv/bin/python ./scripts/analyze.py`
- Stack and DSB workloads, LimeQO+, and the released plan-tree hint grouping: not in scope.
