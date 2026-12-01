"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    analysis = json.load(open(os.path.join(PKG, "results", "extension", "analysis.json")))
    for k, v in data["analysis"].items():
        if analysis.get(k) != v:
            problems.append(f"analysis.{k} differs from analysis.json")
    rows = {}
    for line in open(os.path.join(PKG, "results", "extension", "rows.jsonl")):
        r = json.loads(line)
        rows[(r["seed"], str(r["bulk_size"]))] = r
    seen = 0
    for s in data["seeds"]:
        for arm, vals in s["arms"].items():
            src = rows.get((s["seed"], arm))
            seen += 1
            if src is None or any(src[k] != v for k, v in vals.items()):
                problems.append(f"seed {s['seed']} arm {arm} differs from rows.jsonl")
    if seen != len(rows):
        problems.append(f"projected {seen} rows, source has {len(rows)}")
    rest = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(rest, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({seen} rows, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
