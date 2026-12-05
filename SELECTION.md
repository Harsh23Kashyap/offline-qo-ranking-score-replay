# Paper selection


## Candidate 1: Low Rank Learning for Offline Query Optimization (LimeQO)

- Venue and year: Proceedings of the ACM on Management of Data 3(3), SIGMOD 2025, Article 183. DOI https://doi.org/10.1145/3725412
- Open access: arXiv 2504.06399v1, https://arxiv.org/abs/2504.06399 (15 pages)
- Authors as printed on page 1: Zixuan Yi (University of Pennsylvania), Yao Tian (The Hong Kong University of Science and Technology), Zachary G. Ives (University of Pennsylvania), Ryan Marcus (University of Pennsylvania). Ryan Marcus is the last author, which matches his own home page listing this work under offline query optimization, his first listed active project.
- Code: https://github.com/zixy17/LimeQO, commit d560b2fe7448f246d4cc7a7f8c5b20bebafc06b0 (2026-01-08). LICENSE file read: MIT License, "Copyright (c) 2026 Zixuan Yi".
- Data: the repository ships the four workload latency matrices (`dataset/{job,ceb,stack,dsb}-matrix.csv`, 49 hint columns each) and the initial masks (`dataset/init_*_mask.npy`) inside the MIT-licensed tree. The EXPLAIN plans are a separate Dropbox download, needed only for LimeQO+ and the full `src/run_experiment.py` path. The underlying IMDb, StackExchange and DSB databases are not needed and were not downloaded; their licenses were not checked in this stage.

### Feasibility gate

| Check | Result |
|---|---|
| Authorship | Pass. Professor is an author (last), affiliation University of Pennsylvania on the paper. |
| Access | Pass. arXiv PDF downloaded, sha256 278080b7...7d5. |
| Artifact | Pass. MIT-licensed Python; the demo notebook `limeqo.ipynb` needs only numpy, pandas and matplotlib from pip. No compile-from-source step. |
| Data | Pass. Released latency matrices are in the repository. Local check of the matrices against Table 1: JOB 113 queries, default 181.1 s, optimal 68.1 s (paper: 181 s, 68 s); CEB 3133 queries, default 10587.7 s = 2.94 h, optimal 3688.5 s = 1.02 h (paper: 2.94 h, 1.02 h). |
| Compute fit | Pass, with an unmeasured runtime. The experiment is a replay: offline exploration time is summed from the released latencies, not measured on this laptop, so no live PostgreSQL and no wall-clock study. Each step runs rank-5 ALS for 50 iterations on a 3133 x 49 matrix. Runtime per CEB run has not been measured yet; if it exceeds about 15 minutes, the JOB matrix (113 x 49) carries the same comparison. |
| Scale | Pass. The paper reports the effect on all four workloads, including JOB, the smallest (113 queries). |

### Substance scores

| Criterion | Score | Reason |
|---|---|---|
| Scientific value (30) | 24 | A workload-level, model-guided exploration policy with a no-regression guarantee; the claim (LimeQO beats Random and Greedy at equal exploration time) is testable from released data. |
| Centrality (25) | 23 | Offline query optimization is the first active project on the group page. |
| Headroom (20) | 14 | Open points visible in the paper: censored ALS has no formal analysis (stated in Section 6); rank, alpha and beta sensitivity at small budgets; the Greedy failure case. |
| Scale invariance (15) | 13 | The same matrices the paper used, at full size. |
| Application and fit (10) | 8 | Pure numpy and released data fit a CPU-only laptop. |
| Total (100) | 82 | |

## Chosen paper

Chosen paper: Low Rank Learning for Offline Query Optimization (Yi, Tian, Ives, Marcus; SIGMOD 2025; arXiv 2504.06399v1). It won because it was the first candidate to pass every gate check, its primary result (Figure 5 and Figure 6, CEB: LimeQO lowers total latency from 2.94 h to 1.45 h after 1.5 h of offline exploration) replays from released latency matrices with MIT-licensed pip-installable code, and it avoids live-database timing.
