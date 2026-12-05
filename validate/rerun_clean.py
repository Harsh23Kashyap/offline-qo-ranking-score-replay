"""Clean rerun of every extension run into results/rerun/, then an exact comparison with results/extension/.

Same locked venv (environment/.venv, uv.lock), no new environment build. Bytecode off: python -B plus
PYTHONDONTWRITEBYTECODE=1 and an empty PYTHONPYCACHEPREFIX, so no existing .pyc is read and none is written.
Each run is a fresh subprocess of scripts/run_one.py; nothing from src/ or scripts/ is imported here.
PROTOCOL.md rule: the same seeds on the same lockfile give bit-identical step lists. "seconds" is wall clock
and is excluded.
"""
import json
import os
import subprocess
import sys
import tempfile
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
OLD = os.path.join(PKG, "results", "extension")
NEW = os.path.join(PKG, "results", "rerun", "extension")
OUT = os.path.join(PKG, "results", "rerun.json")
SEEDS = range(1000, 1026)
COHORTS = (("ceb", 1.0), ("job", 1.0))
POLICIES = ("ratio", "absolute")


def main():
    if os.path.exists(OUT) or os.path.exists(NEW):
        sys.exit("rerun output exists; a rerun is never overwritten")
    os.makedirs(NEW)
    pyc = tempfile.mkdtemp(prefix="s111-nopyc-")
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": pyc}
    commands, failures, differences, compared = [], [], [], []
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    for workload, frac in COHORTS:
        for policy in POLICIES:
            for seed in SEEDS:
                name = f"{workload}-{policy}-seed{seed}.json"
                cmd = [PY, "-B", os.path.join(PKG, "scripts", "run_one.py"), "--workload", workload,
                       "--policy", policy, "--seed", str(seed), "--budget-frac", str(frac),
                       "--out", os.path.join(NEW, name)]
                commands.append(" ".join(cmd))
                r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=900)
                if r.returncode != 0:
                    failures.append({"run": name, "returncode": r.returncode, "stderr": r.stderr[-500:]})
                    continue
                old = json.load(open(os.path.join(OLD, name)))
                new = json.load(open(os.path.join(NEW, name)))
                compared.append(name)
                for k in ("workload", "policy", "seed", "steps"):
                    if old[k] != new[k]:
                        differences.append({"run": name, "field": k,
                                            "detail": f"{len(old['steps'])} vs {len(new['steps'])} steps"
                                            if k == "steps" else f"{old[k]} vs {new[k]}"})
    if os.listdir(pyc):
        differences.append({"run": "*", "field": "bytecode", "detail": "bytecode was written to the prefix dir"})
    rec = {"label": "clean rerun",
           "environment": "same locked venv environment/.venv (uv.lock, CPython 3.13), no rebuild; python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, empty PYTHONPYCACHEPREFIX",
           "started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "commands": commands, "output_dir": "results/rerun/extension",
           "compared": ["workload", "policy", "seed", "steps[*] (every field, exact)"],
           "excluded_fields": ["seconds"],
           "tolerances": {"steps": "bit-identical (PROTOCOL.md, Rerun tolerance)"},
           "runs_expected": 104, "runs_compared": len(compared), "failures": failures,
           "matched": not failures and not differences and len(compared) == 104,
           "differences": differences}
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={rec['matched']} compared {len(compared)} of 104, failures {len(failures)}, "
          f"differences {len(differences)}")


if __name__ == "__main__":
    main()
