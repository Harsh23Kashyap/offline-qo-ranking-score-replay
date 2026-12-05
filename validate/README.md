# validate/

Written separately from the producer code; imports nothing from src/ or scripts/.

- `validate_extension.py` (standard library only): recomputes every endpoint, interval, verdict, count and mechanism value from the 104 per-run JSON files and the released matrices, checks data hashes, receipts, membership, identities and step monotonicity, and runs 6 planted corruptions. Writes `results/extension-validation.json` once. Run: `python3 -B validate/validate_extension.py`.
- `rerun_clean.py`: reruns all 104 runs with the locked venv into `results/rerun/extension/` with bytecode off, compares step lists exactly, writes `results/rerun.json` once. Run through `prt heavy` (about 5 minutes).
