"""Check a case file exported from the seed bench against the built data and the sealed rows. Exit 0 only if every field ties back."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def main(path):
    exp = json.load(open(path))
    data = json.load(open(os.path.join(PKG, "website", "dist", "data.json")))
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    rows = {}
    for line in open(os.path.join(PKG, "results", "extension", "rows.jsonl")):
        r = json.loads(line)
        rows[(r["seed"], str(r["bulk_size"]))] = r
    problems = []
    rest = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(rest, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("built data.json does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the built data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append(f"unknown or missing claim ids: {exp.get('claim_ids')}")
    cases = exp.get("cases", [])
    if not cases:
        problems.append("no cases in the export")
    for case in cases:
        for arm, vals in case.get("arms", {}).items():
            src = rows.get((case.get("seed"), arm))
            if src is None:
                problems.append(f"seed {case.get('seed')} arm {arm} not in rows.jsonl")
                continue
            for k, v in vals.items():
                if src.get(k) != v:
                    problems.append(f"seed {case['seed']} arm {arm} field {k}: {v} != {src.get(k)}")
        if set(case.get("arms", {})) != {"1", "4"}:
            problems.append(f"seed {case.get('seed')} lacks one of the two arms")
        a = case.get("arms", {})
        if "difference_fatal" in case and set(a) == {"1", "4"} and case["difference_fatal"] != a["4"]["fatal_failures"] - a["1"]["fatal_failures"]:
            problems.append(f"seed {case['seed']} difference_fatal is wrong")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(cases)} cases)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
