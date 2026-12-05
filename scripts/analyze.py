"""Primary and secondary analysis of results/extension/, as fixed in PROTOCOL.md."""
import glob
import json
import math
import os
import statistics as st
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
import limeqo_replay as lq  # noqa: E402

TIE_MARGIN_S = 108.0
N_PER_ARM = 26
MAX_FAILED = 2


def welch(a, b):
    """Difference mean(a) - mean(b) with a Welch 95% interval (normal approximation, z = 1.96)."""
    d = st.mean(a) - st.mean(b)
    se = math.sqrt(st.variance(a) / len(a) + st.variance(b) / len(b))
    return {"diff_s": d, "lo_s": d - 1.96 * se, "hi_s": d + 1.96 * se, "n_a": len(a), "n_b": len(b)}


def verdict(ci):
    if ci["hi_s"] < -TIE_MARGIN_S:
        return "absolute better"
    if ci["lo_s"] > TIE_MARGIN_S:
        return "ratio better"
    if ci["lo_s"] >= -TIE_MARGIN_S and ci["hi_s"] <= TIE_MARGIN_S:
        return "tie"
    return "inconclusive"


def load(workload, policy):
    runs = []
    for p in sorted(glob.glob(os.path.join(PKG, "results", "extension", f"{workload}-{policy}-seed*.json"))):
        with open(p) as f:
            runs.append(json.load(f))
    return runs


def main():
    data_dir = os.path.join(PKG, "..", "..", "cache", "code", "LimeQO", "dataset")
    out = {}
    for workload in ("ceb", "job"):
        default = float(lq.load(workload, data_dir)[0][:, 0].sum())
        runs = {p: load(workload, p) for p in lq.POLICIES}
        out[workload] = {}
        for frac in (0.25, 0.5, 1.0):
            vals = {p: [lq.latency_at(r["steps"], frac * default) for r in runs[p]] for p in lq.POLICIES}
            ci = welch(vals["absolute"], vals["ratio"])
            v = verdict(ci)
            if min(len(runs[p]) for p in lq.POLICIES) < N_PER_ARM - MAX_FAILED:
                v = "inconclusive (too many failed runs)"
            out[workload][f"at_{frac}"] = {**ci, "verdict": v,
                                           "mean_ratio_s": st.mean(vals["ratio"]),
                                           "mean_absolute_s": st.mean(vals["absolute"])}
        mech = {}
        for p in lq.POLICIES:
            picked, tos, picks, nf_steps, steps = [], 0, 0, 0, 0
            for r in runs[p]:
                for s in r["steps"]:
                    if s["explore_s"] <= 0.5 * default and "nonfinite_pred" in s:
                        steps += 1
                        nf_steps += s["nonfinite_pred"] > 0
                    if s["explore_s"] <= 0.5 * default and s.get("picked_mean_latency_s") is not None:
                        picked.append(s["picked_mean_latency_s"])
                        tos += s["model_timeouts"]
                        picks += s["model_picks"]
            mech[p] = {"mean_picked_row_latency_s": st.mean(picked) if picked else None,
                       "model_timeout_rate": tos / picks if picks else None,
                       "nonfinite_step_fraction": nf_steps / steps if steps else None,
                       "nonfinite_flag": bool(steps) and nf_steps / steps > 0.10,
                       "runs": len(runs[p])}
        out[workload]["mechanism"] = mech
    with integrity.open_new(os.path.join(PKG, "results", "extension-analysis.json")) as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
