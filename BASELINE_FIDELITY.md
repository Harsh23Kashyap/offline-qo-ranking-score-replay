# Baseline fidelity

Written 2026-12-02 before any baseline run. The Verdict section is filled after the run.

## Reported

- Paper: arXiv 2504.06399v1, Section 5.1, Figure 5 (CEB panel) and Figure 6. CEB default workload latency 2.94 h; after 1.5 h of offline exploration (half the default time) LimeQO lowers total latency to 1.45 h. Greedy and Random sit above LimeQO at that budget (read from the Figure 5 bars, no printed value).
- Authors' released outputs: `experiment/ceb/{limeqo,greedy,random}/1.json` to `20.json` at commit d560b2fe. Checked during design (not a baseline run): with exploration time defined as executed time minus the default workload time, the 20 released LimeQO runs give a mean of 1.441 h (SD 123 s) at the 0.5x budget; Greedy 1.642 h (SD 343 s); Random 2.238 h (SD 378 s). The other convention (no subtraction) does not reach 1.45 h at 1.5 h, so the subtraction convention is the one that matches the paper.

## Ours

- Released-output replay for Greedy and Random: we read the authors' 20 JSON runs each; we do not rerun them.
- Our pipeline for LimeQO: `src/limeqo_replay.py`, adapted from the MIT notebook `limeqo.ipynb` (censored ALS rank 5, lambda 0.2, 50 iterations, log1p latencies, m = 8, alpha = 1, beta = 15). Differences from the run that made the released JSON: equal-latency hints count as the same plan (notebook rule) instead of the plan-tree union-find in `src/data/dataset.py`, which needs the EXPLAIN bundle we did not download; seeds are our own (0, 1, 2), so runs are not bit-identical.
- Development slice: CEB only, 3 seeds, stopped once exploration exceeds 1.0x the default time. No retraining of anything; the replay reads released latencies.

## Tolerance

Stated before running:

1. Fidelity of our LimeQO: mean of our 3 seeds at the 0.5x budget lies within 0.10 h of the reported 1.45 h, and each of the 3 seeds lies inside the released 20-run range at 0.5x widened by 0.05 h on each side.
2. Ordering: at the 0.5x budget, our LimeQO mean is below the released Greedy mean and the released Greedy mean is below the released Random mean.
3. Cost: one seed finishes in under 10 minutes on this laptop. Otherwise the evaluation moves to JOB.

## Verdict

Run 2026-12-02 through `prt heavy` (`scripts/run_baseline.py`, log `results/baseline-run.log`, outputs `results/baseline/`). Evidence label: actual local execution for our LimeQO, released-output replay for Greedy and Random.

| Check | Result | Tolerance | Pass |
|---|---|---|---|
| Our LimeQO at 0.5x, 3 seeds | 1.424 h, 1.418 h, 1.391 h; mean 1.411 h | within 0.10 h of 1.45 h | yes (0.039 h off) |
| Each seed inside released range at 0.5x | released 20 runs 1.377 h to 1.509 h, widened to 1.327 h to 1.559 h | all 3 inside | yes (3 of 3) |
| Ordering at 0.5x | ours 1.411 h < released Greedy 1.642 h < released Random 2.238 h | strict order | yes |
| Cost | 6.86 s, 9.18 s, 8.77 s per seed to the 1.0x budget | under 10 minutes | yes |

Verdict: within tolerance on all four checks. Our replay reproduces the reported CEB result and ordering on the development slice.

Caveats kept next to the verdict:
- numpy printed overflow, divide-by-zero and invalid-value warnings inside the ALS matrix products and one overflow in expm1 during the run; Python shows each warning once, so how many steps were affected is unknown. After the baseline we added a per-step count of non-finite predictions (`nonfinite_pred`) without changing the selection logic. The extension reports that count.
- JOB development run (ratio policy, seed 0, `results/baseline/job-ratio-seed0.json`): 3 recorded steps up to the 1.0x budget (exploration 26.6 s, 121.2 s, 183.4 s), total latency 96.4 s once exploration passed 181 s. The JOB curve is too coarse at m = 8 to read the 0.25x and 0.5x budgets, so JOB is only a secondary measure at the 1.0x budget.
