# Ideas

Quick depth: two candidates, no literature search.

## Candidates

1. Absolute-gain ranking. Replace Eq. 6 with current best minus predicted best (seconds). Mechanism: the objective is a sum of seconds, so ranking by seconds saved should spend early exploration on long queries. Cost: one line in the selection rule; the replay is seconds per run.
2. Rank and timeout sensitivity at small budgets. Sweep ALS rank (1, 3, 5, 10) and beta (5, 15, 30) at the 0.25x budget. The skimmed page 12 already carries rank ablations, and the released outputs include CEB LimeQO runs at ranks 1 to 10, so this overlaps reported work.
3. Uncertainty-weighted ranking from an ensemble of ALS restarts. Deferred: five times the compute and a second free parameter.

## Novelty check

Not searched (quick depth). Closest paper already met in the reading: the LimeQO paper itself (Yi, Tian, Ives, Marcus, SIGMOD 2025, https://arxiv.org/abs/2504.06399), whose Greedy baseline ranks by current latency without a model and whose page 12 (skimmed) carries rank ablations. Neither changes the Eq. 6 score with the model held fixed. Bao (Marcus et al., SIGMOD 2021) supplies the 49 hint sets and is online, not offline.

## Chosen hypothesis

Candidate 1. Hypothesis: with the censored ALS model, timeouts and m = 8 held fixed, ranking rows by predicted absolute saving instead of predicted relative saving lowers CEB total latency at an exploration budget of 0.5x the default workload time.

Mechanism check, told apart by two measures logged at every step up to the 0.5x budget:
- If the mechanism holds, the absolute policy picks rows with a higher mean current latency than the ratio policy, and its model timeout rate is not much higher.
- If absolute ranking loses because ALS overestimates savings on long queries, its model timeout rate rises well above the ratio policy's, and the latency gain is absent or negative.
- If absolute ranking picks longer rows but total latency ties, the ranking score is not the bottleneck at this budget.
