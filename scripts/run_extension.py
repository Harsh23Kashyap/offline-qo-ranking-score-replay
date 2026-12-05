"""Sealed extension runner. Refuses to start if the seal is broken or results/extension/ already exists."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

SEEDS = list(range(1000, 1026))
POLICIES = ("ratio", "absolute")
COHORTS = (("ceb", 1.0), ("job", 1.0))
OUT = os.path.join(PKG, "results", "extension")


def main():
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    if os.path.exists(OUT):
        sys.exit(f"{OUT} exists; results are never overwritten. Start a new run directory under an AMENDMENT.")
    os.makedirs(os.path.join(OUT, "receipts"))
    py = os.path.join(PKG, "environment", ".venv", "bin", "python")
    outputs, failures = [], []
    for workload, frac in COHORTS:
        for policy in POLICIES:
            for seed in SEEDS:
                name = f"{workload}-{policy}-seed{seed}"
                out = os.path.join(OUT, name + ".json")
                rec = integrity.run_with_receipt(
                    [py, os.path.join(PKG, "scripts", "run_one.py"), "--workload", workload, "--policy", policy,
                     "--seed", str(seed), "--budget-frac", str(frac), "--out", out],
                    os.path.join(OUT, "receipts", name + ".json.gz"), timeout=900)
                ok = rec["returncode"] == 0 and os.path.exists(out)
                integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                          {"run": name, "ok": ok, "seconds": rec["seconds"]})
                (outputs if ok else failures).append(os.path.relpath(out, PKG) if ok else name)
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0 if not failures else 1, "failure_kept": bool(failures),
                   "failures": failures, "outputs": outputs}, f, indent=1)


if __name__ == "__main__":
    main()
