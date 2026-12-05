# scripts/

- `run_one.py`: one (workload, policy, seed) replay, written once to the path given.
- `run_baseline.py`: our LimeQO replay on CEB, seeds 0 to 2, against the authors' released runs.
- `run_extension.py`: the sealed extension runner (104 runs). Refuses to start if the seal in `results/freeze.json` is broken or `results/extension/` exists.
- `analyze.py`: primary and secondary endpoints from `results/extension/`, as fixed in `PROTOCOL.md`.

All read the released matrices from `../../cache/code/LimeQO/dataset` and run with `environment/.venv/bin/python`.
