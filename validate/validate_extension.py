"""Independent validator for the sealed extension run.

Reads only raw per-run JSON files, receipts, progress.jsonl, the released matrices and PROTOCOL.md rules.
Imports nothing from src/ or scripts/. Standard library only.

Usage: python3 validate/validate_extension.py [--runs DIR] [--out FILE] [--compare-analysis]
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import re
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "..", "..", "cache", "code", "LimeQO", "dataset")
SEEDS = list(range(1000, 1026))
POLICIES = ("ratio", "absolute")
WORKLOADS = ("ceb", "job")
FRACS = (0.25, 0.5, 1.0)
MARGIN = 108.0
Z = 1.96
DATA_SHA = {  # FEASIBILITY.md
    "ceb-matrix.csv": "dc6cd87809277b43583ce62658c002c5c32f1ad4b07f6b261a17ebe129622920",
    "init_ceb_mask.npy": "2648ba3863831e2fb7405b9b46440ea0bbf2ad29c187f74467584c94316011c0",
    "job-matrix.csv": "d2ca376fc4692149630362e187c17e557ae6faa00ffef00b3341e4f006bda645",
    "init_job_mask.npy": "982041e30fc7edfea3cff974d9c4482528dea8d32199ff4d3e90ba55a3aa98f0",
}
NAME_RE = re.compile(r"^(ceb|job)-(ratio|absolute)-seed(\d+)\.json$")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def matrix_stats(workload):
    with open(os.path.join(DATA, f"{workload}-matrix.csv")) as f:
        rows = list(csv.reader(f))[1:]
    vals = [[float(x) for x in r[1:]] for r in rows]
    return {"rows": len(vals), "cols": len(vals[0]), "default_s": sum(r[0] for r in vals),
            "optimal_s": sum(min(r) for r in vals)}


def load_runs(run_dir):
    runs = {}
    for fn in sorted(os.listdir(run_dir)):
        if NAME_RE.match(fn):
            with open(os.path.join(run_dir, fn)) as f:
                runs[fn] = json.load(f)
    return runs


def endpoint(steps, budget, default_s):
    """PROTOCOL.md: total latency at the last recorded step at or below the budget."""
    val = default_s
    for s in steps:
        if s["explore_s"] <= budget:
            val = s["total_latency_s"]
    return val


def welch(a, r):
    ma, mr = sum(a) / len(a), sum(r) / len(r)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vr = sum((x - mr) ** 2 for x in r) / (len(r) - 1)
    d, h = ma - mr, Z * math.sqrt(va / len(a) + vr / len(r))
    lo, hi = d - h, d + h
    if hi < -MARGIN:
        v = "absolute better"
    elif lo > MARGIN:
        v = "ratio better"
    elif lo >= -MARGIN and hi <= MARGIN:
        v = "tie"
    else:
        v = "inconclusive"
    return {"diff_s": d, "lo_s": lo, "hi_s": hi, "n_a": len(a), "n_b": len(r), "verdict": v,
            "mean_ratio_s": mr, "mean_absolute_s": ma}


def mechanism(runs_wp, budget):
    """Up to the budget. PROTOCOL.md does not fix how picked-row latency is averaged, so two forms are kept:
    the mean of per-step means over steps with model picks (the form the analysis reports, identified when the
    first dry run disagreed) and the picks-weighted mean. Timeout rate is pooled timeouts / picks."""
    picks = tout = nonfin = nsteps = 0
    lat = 0.0
    step_means = []
    for d in runs_wp:
        for s in d["steps"]:
            if s["explore_s"] > budget:
                break
            if "model_picks" not in s:
                continue
            nsteps += 1
            nonfin += s["nonfinite_pred"] > 0
            if s["model_picks"]:
                picks += s["model_picks"]
                tout += s["model_timeouts"]
                lat += s["picked_mean_latency_s"] * s["model_picks"]
                step_means.append(s["picked_mean_latency_s"])
    return {"mean_picked_row_latency_s": sum(step_means) / len(step_means) if step_means else 0.0,
            "picks_weighted_picked_row_latency_s": lat / picks if picks else 0.0,
            "model_timeout_rate": tout / picks if picks else 0.0,
            "nonfinite_step_fraction": nonfin / nsteps if nsteps else 0.0,
            "runs": len(runs_wp)}


def check(runs, stats, analysis):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = {f"{w}-{p}-seed{s}.json" for w in WORKLOADS for p in POLICIES for s in SEEDS}
    add("membership: 104 expected files, no extras", set(runs) == expected,
        f"{len(set(runs) & expected)} of {len(expected)} present, {len(set(runs) - expected)} extra")
    bad_id = [fn for fn, d in runs.items()
              if NAME_RE.match(fn).groups() != (d.get("workload"), d.get("policy"), str(d.get("seed")))]
    add("identity: file name matches workload, policy, seed fields", not bad_id, f"mismatched: {bad_id[:5]}")

    bad_steps = []
    for fn, d in runs.items():
        st, w = d["steps"], d.get("workload")
        if w not in stats or not st:
            bad_steps.append((fn, "no steps or unknown workload"))
            continue
        dflt, opt = stats[w]["default_s"], stats[w]["optimal_s"]
        full = ("model_picks", "model_timeouts", "random_fill", "nonfinite_pred", "picked_mean_latency_s")
        for i, s in enumerate(st):
            if not all(k in s for k in full):
                if i != len(st) - 1 or set(s) != {"explore_s", "total_latency_s"}:
                    bad_steps.append((fn, i, "step lacks count fields and is not the terminal record"))
                    continue
            elif not all(isinstance(s[k], int) and s[k] >= 0 for k in
                       ("model_picks", "model_timeouts", "random_fill", "nonfinite_pred")):
                bad_steps.append((fn, i, "negative or non-integer count"))
            if "model_picks" in s and s["model_timeouts"] > s["model_picks"]:
                bad_steps.append((fn, i, "timeouts exceed picks"))
            if not (opt - 1e-6 <= s["total_latency_s"] <= dflt + 1e-6):
                bad_steps.append((fn, i, "total outside [optimal, default]"))
            if not all(math.isfinite(s[k]) for k in ("explore_s", "total_latency_s")):
                bad_steps.append((fn, i, "non-finite"))
            if i and st[i]["explore_s"] < st[i - 1]["explore_s"]:
                bad_steps.append((fn, i, "explore_s decreases"))
            if i and st[i]["total_latency_s"] > st[i - 1]["total_latency_s"] + 1e-9:
                bad_steps.append((fn, i, "total latency increases"))
    add("identities: counts, bounds, monotone explore time and total latency", not bad_steps,
        f"{len(bad_steps)} violations; first: {bad_steps[:3]}")

    recomputed = {}
    for w in WORKLOADS:
        dflt = stats[w]["default_s"]
        recomputed[w] = {}
        for frac in FRACS:
            b = frac * dflt
            arms = {p: [endpoint(runs[f"{w}-{p}-seed{s}.json"]["steps"], b, dflt)
                        for s in SEEDS if f"{w}-{p}-seed{s}.json" in runs] for p in POLICIES}
            if all(len(v) > 1 for v in arms.values()):
                recomputed[w][f"at_{frac}"] = welch(arms["absolute"], arms["ratio"])
        recomputed[w]["mechanism"] = {
            p: mechanism([runs[f"{w}-{p}-seed{s}.json"] for s in SEEDS if f"{w}-{p}-seed{s}.json" in runs],
                         0.5 * dflt) for p in POLICIES}

    if analysis is not None:
        diffs = []
        for w in WORKLOADS:
            for key, rec in analysis.get(w, {}).items():
                mine = recomputed[w].get(key, {})
                if key == "mechanism":
                    for p in POLICIES:
                        for k, v in mine.get(p, {}).items():
                            if k == "picks_weighted_picked_row_latency_s":
                                continue
                            ref = rec.get(p, {}).get(k)
                            if ref is None or abs(ref - v) > 1e-6 * max(1.0, abs(ref)):
                                diffs.append(f"{w}.mechanism.{p}.{k}: {ref} vs {v}")
                    continue
                for k, ref in rec.items():
                    v = mine.get(k)
                    if isinstance(ref, str) or isinstance(v, str):
                        if ref != v:
                            diffs.append(f"{w}.{key}.{k}: {ref} vs {v}")
                    elif v is None or abs(ref - v) > 1e-6 * max(1.0, abs(ref)):
                        diffs.append(f"{w}.{key}.{k}: {ref} vs {v}")
        add("recomputed endpoints, intervals, verdicts, counts and mechanism match extension-analysis.json",
            not diffs, f"{len(diffs)} mismatches; first: {diffs[:4]}")
    mech = recomputed["ceb"]["mechanism"]
    add("mechanism direction (absolute picks longer rows) holds under both averaging forms",
        all(mech["absolute"][k] > mech["ratio"][k]
            for k in ("mean_picked_row_latency_s", "picks_weighted_picked_row_latency_s")),
        json.dumps({p: {k: round(v, 3) for k, v in mech[p].items()} for p in POLICIES}))
    return checks, recomputed


def provenance_checks(run_dir):
    checks = []
    for fn, h in DATA_SHA.items():
        checks.append({"name": f"data hash {fn}", "ok": sha(os.path.join(DATA, fn)) == h, "detail": h})
    rec_dir = os.path.join(run_dir, "receipts")
    bad = []
    names = [f"{w}-{p}-seed{s}" for w in WORKLOADS for p in POLICIES for s in SEEDS]
    for n in names:
        try:
            r = json.loads(gzip.open(os.path.join(rec_dir, n + ".json.gz")).read())
        except OSError:
            bad.append((n, "missing receipt"))
            continue
        cmd = r["cmd"] if isinstance(r["cmd"], list) else []
        w, p, s = n.split("-")
        want = ["--workload", w, "--policy", p, "--seed", s[4:]]
        if r.get("returncode") != 0 or r.get("timed_out") or any(x not in cmd for x in want):
            bad.append((n, "receipt return code, timeout or arguments"))
    checks.append({"name": "receipts: 104 exit 0, arguments match the run", "ok": not bad,
                   "detail": f"{len(names) - len(bad)} of {len(names)} good; {bad[:3]}"})
    prog = [json.loads(line) for line in open(os.path.join(run_dir, "progress.jsonl")) if line.strip()]
    ok_runs = {x["run"] for x in prog if x.get("ok")}
    checks.append({"name": "progress.jsonl: every run ok", "ok": ok_runs == set(names),
                   "detail": f"{len(ok_runs)} of {len(names)} ok"})
    return checks


def corruption_tests(runs, stats, analysis):
    import copy
    tests = []

    def rejected(mutated):
        checks, _ = check(mutated, stats, analysis)
        return not all(c["ok"] for c in checks)

    m = copy.deepcopy(runs)
    m["ceb-ratio-seed1000.json"]["steps"].reverse()
    tests.append({"name": "reorder steps of one CEB ratio run", "rejected": rejected(m)})

    m = copy.deepcopy(runs)
    budget = 0.5 * stats["ceb"]["default_s"]
    st = m["ceb-absolute-seed1003.json"]["steps"]
    idx = max(i for i, s in enumerate(st) if s["explore_s"] <= budget)
    nxt = st[idx + 1]["total_latency_s"] if idx + 1 < len(st) else stats["ceb"]["optimal_s"]
    st[idx]["total_latency_s"] = (st[idx]["total_latency_s"] + nxt) / 2 if st[idx]["total_latency_s"] > nxt \
        else st[idx]["total_latency_s"] - 1.0
    tests.append({"name": "change one primary-endpoint score (monotone-preserving)", "rejected": rejected(m)})

    m = copy.deepcopy(runs)
    del m["ceb-ratio-seed1025.json"]
    tests.append({"name": "drop one CEB ratio run", "rejected": rejected(m)})

    m = copy.deepcopy(runs)
    m["ceb-ratio-seed1025.json"] = copy.deepcopy(m["ceb-ratio-seed1024.json"])
    m["ceb-ratio-seed1025.json"]["seed"] = 1025
    tests.append({"name": "replace one run with a duplicate of another seed", "rejected": rejected(m)})

    m = copy.deepcopy(runs)
    m["ceb-absolute-seed1010.json"]["policy"] = "ratio"
    tests.append({"name": "flip policy label inside one run", "rejected": rejected(m)})

    m = copy.deepcopy(runs)
    a, r = "ceb-absolute-seed1010.json", "ceb-ratio-seed1010.json"
    m[a], m[r] = m[r], m[a]
    m[a]["policy"], m[r]["policy"] = "absolute", "ratio"
    tests.append({"name": "swap arm membership of one seed with consistent labels", "rejected": rejected(m)})
    return tests


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=os.path.join(PKG, "results", "extension"))
    ap.add_argument("--out", default=os.path.join(PKG, "results", "extension-validation.json"))
    a = ap.parse_args()
    if os.path.exists(a.out):
        sys.exit(f"{a.out} exists; validation records are never overwritten")
    stats = {w: matrix_stats(w) for w in WORKLOADS}
    runs = load_runs(a.runs)
    apath = os.path.join(PKG, "results", "extension-analysis.json")
    analysis = json.load(open(apath))
    checks = provenance_checks(a.runs)
    checks.append({"name": "matrix shapes CEB 3133 x 49, JOB 113 x 49",
                   "ok": (stats["ceb"]["rows"], stats["ceb"]["cols"], stats["job"]["rows"], stats["job"]["cols"])
                   == (3133, 49, 113, 49), "detail": json.dumps(stats)})
    c2, recomputed = check(runs, stats, analysis)
    checks += c2
    tests = corruption_tests(runs, stats, analysis)
    inputs = {os.path.relpath(os.path.join(a.runs, fn), PKG): sha(os.path.join(a.runs, fn)) for fn in sorted(runs)}
    inputs["results/extension-analysis.json"] = sha(apath)
    prim = recomputed["ceb"]["at_0.5"]
    rec = {"validator": "validate/validate_extension.py", "inputs": inputs,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests,
           "notes": ["PROTOCOL.md does not say how mean picked-row latency is averaged. A first dry run with a "
                     "picks-weighted mean disagreed with the analysis (CEB 26.5 s ratio, 43.7 s absolute); the reported "
                     "values equal the mean of per-step means. Both forms are recorded; the direction is the same.",
                     "The last step of every run is a terminal record with only explore_s and total_latency_s."],
           "recomputed": {"primary_endpoint": prim["diff_s"], "primary": prim, "all": recomputed,
                          "default_s": {w: stats[w]["default_s"] for w in WORKLOADS},
                          "runs_read": len(runs)}}
    with open(a.out, "x") as f:
        json.dump(rec, f, indent=1)
    print(f"passed={rec['passed']} checks {sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions rejected {sum(t['rejected'] for t in tests)}/{len(tests)} "
          f"primary diff {prim['diff_s']:.1f} s [{prim['lo_s']:.1f}, {prim['hi_s']:.1f}] {prim['verdict']}")


if __name__ == "__main__":
    main()
