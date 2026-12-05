# Environment

Fresh machine setup:

1. Install uv (https://docs.astral.sh/uv/) and git.
2. Clone the upstream data and pin the commit next to the package, at `../../cache/code/LimeQO` relative to the package root:
   `git clone https://github.com/zixy17/LimeQO && git -C LimeQO checkout d560b2fe7448f246d4cc7a7f8c5b20bebafc06b0`
3. From this folder: `uv sync` (uses `uv.lock`; Python 3.11 to 3.14).
4. Check: `.venv/bin/python -m pytest -q ../tests`.

Only `dataset/*-matrix.csv`, `dataset/init_*_mask.npy` and, for the baseline, `experiment/ceb/{limeqo,greedy,random}/*.json` are read from the clone. The EXPLAIN plan bundle is not needed.
