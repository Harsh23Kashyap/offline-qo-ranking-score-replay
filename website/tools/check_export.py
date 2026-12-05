"""Check a seed-bench export against the package's own run files.

Usage (from the package folder): python3 website/tools/check_export.py <export.json>
Exit 0 only if the provenance matches website/dist/data.json and every exported value equals the value
recomputed from results/extension/<file> (budget rule: the last step whose exploration time is at most
budget x default workload time).
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FIELDS = ("explore_s", "total_latency_s", "model_picks", "model_timeouts", "picked_mean_latency_s")


def r3(x):
    return None if x is None else round(float(x), 3)


def step_at(steps, limit):
    best = None
    for s in steps:
        if r3(s["explore_s"]) <= limit:
            best = s
    return best


def main(path):
    exp = json.load(open(path))
    data = json.load(open(os.path.join(PKG, "website", "dist", "data.json")))
    claims = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if exp.get("schema") != 1 or exp.get("kind") != "seed-bench-case":
        problems.append("not a seed-bench case file")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the built data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claims:
        problems.append("claim ids missing or unknown")
    w, seed, budget = exp.get("workload"), str(exp.get("seed")), exp.get("budget")
    if w not in data["default_s"] or budget not in data["budgets"]:
        problems.append("unknown workload or budget")
        return problems
    limit = data["budget_s"][w][data["budgets"].index(budget)]
    if limit != r3(budget * data["default_s"][w]):
        problems.append("built budget table differs from default_s")
    if r3(exp.get("budget_s")) != limit:
        problems.append("budget_s differs")
    totals = {}
    for policy in ("ratio", "absolute"):
        got = exp.get("arms", {}).get(policy)
        if not got:
            problems.append(f"{policy} arm missing")
            continue
        rel = f"results/extension/{w}-{policy}-seed{seed}.json"
        if got.get("file") != rel:
            problems.append(f"{policy} file differs")
            continue
        raw = open(os.path.join(PKG, rel), "rb").read()
        if hashlib.sha256(raw).hexdigest() != got.get("sha256"):
            problems.append(f"{policy} sha256 differs")
        rec = json.loads(raw)
        step = step_at(rec["steps"], limit)
        want = {k: (r3(step.get(k)) if step else None) for k in FIELDS}
        for k in FIELDS:
            if got.get("step", {}).get(k) != want[k]:
                problems.append(f"{policy} {k}: export {got.get('step', {}).get(k)} vs file {want[k]}")
        totals[policy] = want["total_latency_s"]
    if len(totals) == 2 and None not in totals.values():
        diff = round(totals["absolute"] - totals["ratio"], 3)
        if r3(exp.get("absolute_minus_ratio_s")) != diff:
            problems.append(f"difference: export {exp.get('absolute_minus_ratio_s')} vs recomputed {diff}")
    return problems


if __name__ == "__main__":
    found = main(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
