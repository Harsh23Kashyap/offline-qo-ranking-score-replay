"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def r3(x):
    return None if x is None else round(float(x), 3)


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    validation = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    problems = []
    if not validation.get("passed"):
        problems.append("extension validation did not pass")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    for cid in data["bench_claim_ids"]:
        if cid not in claims:
            problems.append(f"bench claim id {cid} not in claims.json")
    for w, v in data["default_s"].items():
        if v != r3(validation["recomputed"]["default_s"][w]):
            problems.append(f"default_s {w} differs")
    for w, limits in data["budget_s"].items():
        if limits != [r3(b * data["default_s"][w]) for b in data["budgets"]]:
            problems.append(f"budget_s {w} differs")
    fields = data["step_fields"]
    seen = 0
    for w, seeds in data["bench"].items():
        for seed, pair in seeds.items():
            for policy, run in pair.items():
                seen += 1
                path = os.path.join(PKG, run["file"])
                if hashlib.sha256(open(path, "rb").read()).hexdigest() != run["sha256"]:
                    problems.append(f"{run['file']} sha256 differs")
                if validation["inputs"].get(run["file"]) != run["sha256"]:
                    problems.append(f"{run['file']} not in the validation inputs")
                rec = json.load(open(path))
                if (rec["workload"], str(rec["seed"]), rec["policy"]) != (w, seed, policy):
                    problems.append(f"{run['file']} label differs")
                want = [[r3(s.get(k)) for k in fields] for s in rec["steps"]]
                if want != run["steps"]:
                    problems.append(f"{run['file']} steps differ")
    expected = sum(1 for k in validation["inputs"] if k.startswith("results/extension/"))
    if seen != expected:
        problems.append(f"{seen} runs projected, {expected} validated")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print(f"projection check {'FAIL' if problems else 'PASS'}: {seen} runs, {len(data['claims'])} claims")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
