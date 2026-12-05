"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
VALIDATION = os.path.join(PKG, "results", "extension-validation.json")
STEP_FIELDS = ("explore_s", "total_latency_s", "model_picks", "model_timeouts", "picked_mean_latency_s")
WORKLOADS = ("ceb", "job")
POLICIES = ("ratio", "absolute")
BUDGETS = (0.25, 0.5, 1.0)
CLAIM_IDS = ["C1", "C2", "C8", "C11", "C12", "C13"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def r3(x):
    return None if x is None else round(float(x), 3)


def bench(validation):
    runs = {}
    for rel, digest in sorted(validation["inputs"].items()):
        if not rel.startswith("results/extension/"):
            continue
        rec = json.load(open(os.path.join(PKG, rel)))
        steps = [[r3(s.get(k)) for k in STEP_FIELDS] for s in rec["steps"]]
        runs.setdefault(rec["workload"], {}).setdefault(str(rec["seed"]), {})[rec["policy"]] = {
            "file": rel, "sha256": digest, "steps": steps}
    for w in WORKLOADS:
        for seed, pair in runs[w].items():
            assert set(pair) == set(POLICIES), f"{w} seed {seed} lacks a policy"
    return runs


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    validation = json.load(open(VALIDATION))
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["step_fields"] = list(STEP_FIELDS)
    data["budgets"] = list(BUDGETS)
    data["default_s"] = {w: r3(validation["recomputed"]["default_s"][w]) for w in WORKLOADS}
    data["budget_s"] = {w: [r3(b * data["default_s"][w]) for b in BUDGETS] for w in WORKLOADS}
    data["bench_claim_ids"] = CLAIM_IDS
    data["bench"] = bench(validation)
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
