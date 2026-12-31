# Ranking score replay study for offline query optimization

This project reproduces one result from Low Rank Learning for Offline Query Optimization (LimeQO, SIGMOD 2025, arXiv 2504.06399v1) and tests one change to its method. All runs replay the latency matrices released with the paper's code (https://github.com/zixy17/LimeQO at commit d560b2fe, MIT). No database was run.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/offline-qo-ranking-score-replay/)
- [GitHub repository](https://github.com/Harsh23Kashyap/offline-qo-ranking-score-replay)

## Question

LimeQO picks which query and hint pair to try next by a ratio score (Eq. 6). Does ranking by predicted absolute saving in seconds lower CEB total workload latency at the 0.5x exploration budget?

## Finding

No. Over 26 seeds per arm (seeds 1000 to 1025), mean CEB total latency at the 0.5x budget is 5181.3 s with the paper's ratio score and 5438.0 s with the absolute score. The absolute score is worse by 256.8 s, 95% interval [212.2, 301.3] s. The hypothesis failed; the paper's ratio score is supported.

The control is the ratio score itself, run on the same seeds in the same code. Secondary results (absolute minus ratio, 26 vs 26 seeds): CEB 0.25x +134.3 s [46.3, 222.2] inconclusive, CEB 1.0x +181.1 s [148.0, 214.2] ratio better, JOB 1.0x +2.3 s [-10.0, 14.5] tie. Details are in `FINDINGS.md` and `CLAIMS.md`.

## What was reproduced, extended and measured

- Reproduced (actual local execution): our LimeQO replay on CEB gives 1.424, 1.418 and 1.391 h at 0.5x over 3 seeds (mean 1.411 h), against 1.441 h for the authors' 20 released runs and 1.45 h in the paper. Released Greedy runs reach 1.642 h and released Random runs 2.238 h at the same budget.
- Extended (actual local execution): 104 of 104 runs (CEB and JOB, ratio and absolute, 26 seeds each).
- Checked: a separately implemented local validation recomputed every endpoint (12 of 12 checks) and rejected 6 of 6 planted corruptions; a clean rerun repeated 104 of 104 runs with bit-identical step lists.
- The site (`website/`) shows the finding, the control, the limits and a seed bench that replays any of the 104 saved runs step by step, with an export that `website/tools/check_export.py` recomputes.

## Install and run

Requirements: uv, git, Python 3.11 to 3.14, Node with npm.

1. Data: `git clone https://github.com/zixy17/LimeQO ../../cache/code/LimeQO && git -C ../../cache/code/LimeQO checkout d560b2fe7448f246d4cc7a7f8c5b20bebafc06b0` (from this folder; the scripts read `../../cache/code/LimeQO/dataset`).
2. Environment: `cd environment && uv sync`.
3. Tests: `environment/.venv/bin/python -m pytest -q tests` (7 tests).
4. Validator: `python3 -B validate/validate_extension.py --out "$(mktemp -d)/validation.json"`.
5. Rerun: `environment/.venv/bin/python validate/rerun_clean.py` (about 5 minutes; refuses to overwrite an existing rerun).
6. Site: `cd website && npm ci && npm run check && npm run build && npm run preview`. The preview binds 127.0.0.1.

## Evidence labels

`actual local execution` (baseline and extension runs), `released-output replay` (the authors' released LimeQO, Greedy and Random runs), `separately implemented local validation`, `clean rerun`, `locally QA checked` (the site), `awaiting deployment`.

## Limits

- Replay of latencies measured once by the authors on one machine (AMD Ryzen 5 3600, PostgreSQL 16.1, 49 hint sets). No new query was executed.
- Two workloads only (CEB and JOB). Stack, DSB and LimeQO+ were not tested.
- One alternative score was tried.
- The rerun used the same machine and BLAS build.
- The picked-row latency averaging rule was chosen after a validation mismatch; it is a disclosed definition, not a pre-registered one.

## Licenses and credits

Our code is MIT (`LICENSE`). `src/limeqo_replay.py` adapts MIT code from LimeQO; see `THIRD_PARTY_NOTICES.md` and `DATA_AND_LICENSES.md`.

Harsh Kashyap conducted this independent study. It has no affiliation with or endorsement from the paper’s authors or their institutions.
