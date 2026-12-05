"""Development-slice baseline: our LimeQO replay on CEB (seeds 0 to 2) against the authors' released runs."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
import limeqo_replay as lq  # noqa: E402

UPSTREAM = os.path.join(PKG, "..", "..", "cache", "code", "LimeQO")
OUT = os.path.join(PKG, "results", "baseline")


def released_at(method, frac, default_time):
    vals = []
    for i in range(1, 21):
        with open(os.path.join(UPSTREAM, "experiment", "ceb", method, f"{i}.json")) as f:
            run = json.load(f)
        steps = [{"explore_s": r["exec_time"] - default_time, "total_latency_s": r["total_latency"]} for r in run]
        vals.append(lq.latency_at(steps, frac * default_time))
    return vals


def main():
    matrix, init_mask = lq.load("ceb", os.path.join(UPSTREAM, "dataset"))
    default_time = float(matrix[:, 0].sum())
    ours = {}
    for seed in (0, 1, 2):
        t0 = time.time()
        steps = lq.run(matrix, init_mask, "ratio", seed, budget_s=1.0 * default_time)
        secs = time.time() - t0
        with integrity.open_new(os.path.join(OUT, f"ours-ratio-seed{seed}.json")) as f:
            json.dump({"seed": seed, "seconds": round(secs, 2), "steps": steps}, f)
        ours[seed] = {"seconds": round(secs, 2),
                      **{f"at_{x}": lq.latency_at(steps, x * default_time) for x in (0.25, 0.5, 1.0)}}
        integrity.append_progress(os.path.join(OUT, "progress.jsonl"), {"seed": seed, **ours[seed]})
    released = {m: {f"at_{x}": released_at(m, x, default_time) for x in (0.25, 0.5, 1.0)}
                for m in ("limeqo", "greedy", "random")}
    with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump({"default_time_s": default_time, "ours_ratio": ours, "released": released}, f, indent=1)


if __name__ == "__main__":
    main()
