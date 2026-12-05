# tests/

`test_replay.py` holds 7 pytest cases: exploration-time accounting, that the two policies rank rows differently, that a run never regresses and is seeded, budget lookup, the verdict bands, and that the runner refuses to start without a valid seal. Run from the package folder: `environment/.venv/bin/python -m pytest -q tests`.
