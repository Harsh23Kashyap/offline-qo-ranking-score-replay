"""Worker: one (workload, policy, seed) replay, written once to the given path."""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
import limeqo_replay as lq  # noqa: E402

DATA = os.path.join(PKG, "..", "..", "cache", "code", "LimeQO", "dataset")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workload", required=True)
    ap.add_argument("--policy", choices=lq.POLICIES, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--budget-frac", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    matrix, init_mask = lq.load(a.workload, DATA)
    t0 = time.time()
    steps = lq.run(matrix, init_mask, a.policy, a.seed, budget_s=a.budget_frac * float(matrix[:, 0].sum()))
    with integrity.open_new(a.out) as f:
        json.dump({"workload": a.workload, "policy": a.policy, "seed": a.seed,
                   "seconds": round(time.time() - t0, 2), "steps": steps}, f)


if __name__ == "__main__":
    main()
