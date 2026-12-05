# Feasibility

## Tools

- Python 3.13.14 (uv-managed CPython), uv 0.11.31 (Homebrew).
- numpy 2.2.6, pandas 2.2.3, pytest 8.3.5; full resolution in `environment/uv.lock` (11 packages).
- No torch, scikit-learn or tqdm: the replay path does not need them. No database.

## Install commands used

```
cd environment
uv lock
uv sync
```

## Pinned inputs

LimeQO repository at d560b2fe7448f246d4cc7a7f8c5b20bebafc06b0, shallow clone in the shared cache (`cache/code/LimeQO`). sha256 of the inputs read:

| File | sha256 |
|---|---|
| dataset/ceb-matrix.csv | dc6cd87809277b43583ce62658c002c5c32f1ad4b07f6b261a17ebe129622920 |
| dataset/init_ceb_mask.npy | 2648ba3863831e2fb7405b9b46440ea0bbf2ad29c187f74467584c94316011c0 |
| dataset/job-matrix.csv | d2ca376fc4692149630362e187c17e557ae6faa00ffef00b3341e4f006bda645 |
| dataset/init_job_mask.npy | 982041e30fc7edfea3cff974d9c4482528dea8d32199ff4d3e90ba55a3aa98f0 |

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 7 passed in 1.23 s.
- CEB replay, ratio policy, to the 1.0x budget: 6.86 s, 9.18 s, 8.77 s for seeds 0 to 2.
- JOB replay, ratio policy, seed 0, to the 1.0x budget: 0.02 s, 3 recorded steps.
- Planned extension: 26 seeds x 2 policies on CEB (about 52 x 9 s, roughly 8 minutes) plus the same on JOB (under 1 minute). Disk: each CEB run JSON is a few tens of kB.
