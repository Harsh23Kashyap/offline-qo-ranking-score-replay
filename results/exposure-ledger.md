# Exposure ledger

What has been looked at before the seal, so the evaluation cohort stays unseen.

| Date | What | Workload | Policy | Seeds | Purpose |
|---|---|---|---|---|---|
| 2026-12-02 | Authors' released runs, `experiment/ceb/{limeqo,greedy,random}/1..20.json` | CEB | ratio (paper), Greedy, Random | authors' runs | baseline check and SD for the power calculation |
| 2026-12-02 | `scripts/run_baseline.py` | CEB | ratio | 0, 1, 2 | baseline fidelity |
| 2026-12-02 | `scripts/run_one.py` | JOB | ratio | 0 | development check of JOB step resolution |
| 2026-12-02 | `tests/test_replay.py` on a 12 x 6 synthetic matrix | toy | ratio, absolute | 3 | unit tests |

The absolute policy has not been run on any real workload. Evaluation seeds 1000 to 1025 have not been run under either policy.
