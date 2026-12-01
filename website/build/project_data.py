"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ROW_FIELDS = ("preemptions", "bulk_events", "fatal_failures", "fatal_at_bulk", "value", "nodes", "throughput")
ANALYSIS_FIELDS = ("n_pairs", "mean_diff_fatal", "ci95", "discordant_pairs", "mean_preemptions", "mean_fatal", "mean_value", "mechanism_share_fatal_at_bulk", "rate_matched", "verdict")
SAVED_SEED = 1


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_rows():
    by_seed = {}
    for line in open(os.path.join(PKG, "results", "extension", "rows.jsonl")):
        r = json.loads(line)
        assert r["rate"] == 0.25
        by_seed.setdefault(r["seed"], {})[str(r["bulk_size"])] = {k: r[k] for k in ROW_FIELDS}
    return [{"seed": s, "arms": by_seed[s]} for s in sorted(by_seed)]


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    analysis = json.load(open(os.path.join(PKG, "results", "extension", "analysis.json")))
    seeds = load_rows()
    assert len(seeds) == analysis["n_pairs"] and all(set(s["arms"]) == {"1", "4"} for s in seeds)
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "rate": 0.25,
        "saved_seed": SAVED_SEED,
        "analysis": {k: analysis[k] for k in ANALYSIS_FIELDS},
        "seeds": seeds,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(seeds), "seeds")


if __name__ == "__main__":
    main()
