# Gap

## Demonstrated

LimeQO (arXiv 2504.06399v1, Section 5.1, Figures 5 and 6) treats a repetitive workload as a query-by-hint latency matrix (49 PostgreSQL 16.1 hint sets), completes it with censored ALS (rank 5), and explores the rows with the largest predicted relative improvement, (current best minus predicted best) / predicted best (Eq. 6). On CEB (3133 queries, default 2.94 h, optimal 1.02 h) it reaches 1.45 h after 1.5 h of offline exploration, below Greedy and Random at equal exploration time. Assumptions: a repetitive workload, stable latencies between offline and online runs, coarse hints only, latencies measured once offline on one machine (AMD Ryzen 5 3600) and replayed.

## Reproducible here

The result replays from released latency matrices, so no database is needed. Our adaptation of the MIT notebook gives 1.411 h at the 0.5x budget on CEB (mean of 3 seeds) against 1.441 h for the authors' 20 released runs and 1.45 h in the paper (BASELINE_FIDELITY.md). Each CEB run takes under 10 s.

## Weakness

The ranking score in Eq. 6 is a ratio, while the objective is total workload latency, a sum of absolute seconds. A query predicted to drop from 0.2 s to 0.02 s scores 9, a query predicted to drop from 600 s to 300 s scores 1, yet the second saves about 1700 times more workload time. In the 11 pages read, the paper does not test the ranking score itself; the skimmed page 12 carries rank and LimeQO+ ablations (figure number not checked), which also hold Eq. 6 fixed. A counter-argument the paper's design implies: the ratio may protect against ALS overestimating savings on long queries, because a wrong prediction on a long query costs a long timeout.

## Prior work

The paper's own Greedy baseline ranks rows by current latency alone, the extreme absolute ordering with no model, and loses to LimeQO at 0.5x (released runs: 1.642 h vs 1.441 h). That shows model guidance helps; it does not separate the model from the ranking score. No later work was searched (quick depth).

## Outcomes

- Useful: the absolute score lowers CEB total latency at the 0.5x budget by more than 108 s (0.03 h) with the 95% interval excluding the tie band, or it is worse by the same margin, which supports the paper's choice with evidence it did not report.
- Tie: the 95% interval of the difference sits inside plus or minus 108 s; the ranking score does not matter at this budget.
- Failure: the replay breaks (non-finite predictions dominate), or the interval straddles a margin edge (inconclusive at the sealed cohort size).
