"""Independent validator for the sealed extension run.

Recomputes the primary endpoint, every count and the verdict from results/extension/rows.jsonl,
using only PROTOCOL.md (cohort, arms, analysis plan, verdict order). Imports nothing from src/ or scripts/.
Usage: python3 -B validate/validate_extension.py [rows.jsonl] [analysis.json] [out.json]
"""
import copy
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RATE = 0.25
ARMS = (1, 4)
SEEDS = list(range(1, 401))
MARGIN, TIE, FLOOR, RATE_TOL = 0.3, 0.15, 30, 0.05
FIELDS = {"rate", "seed", "bulk_size", "preemptions", "interval_hr", "life_hr", "fatal_failures", "nodes",
          "throughput", "cost_per_hr", "value", "steps", "bulk_events", "fatal_at_bulk"}
TOL = 1e-9


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def canonical_digest(rows):
    """Order-independent digest: the protocol allows any row order (imap_unordered)."""
    lines = sorted(json.dumps(r, sort_keys=True) for r in rows)
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def recompute(rows):
    by = {(r["bulk_size"], r["seed"]): r for r in rows}
    diffs = [by[(4, s)]["fatal_failures"] - by[(1, s)]["fatal_failures"] for s in SEEDS]
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1))
    se = sd / math.sqrt(n)
    ci95 = [mean - 1.96 * se, mean + 1.96 * se]
    ci90 = [mean - 1.645 * se, mean + 1.645 * se]
    disc = sum(d != 0 for d in diffs)
    arm = {b: [by[(b, s)] for s in SEEDS] for b in ARMS}
    pre = {b: sum(r["preemptions"] for r in arm[b]) / n for b in ARMS}
    matched = abs(pre[4] - pre[1]) / pre[1] < RATE_TOL
    fatal4 = sum(r["fatal_failures"] for r in arm[4])
    mech = sum(r["fatal_at_bulk"] for r in arm[4]) / fatal4 if fatal4 else None
    if not matched or disc < FLOOR:
        verdict = "inconclusive"
    elif ci95[0] > 0 and mean >= MARGIN:
        verdict = "supported"
    elif ci90[0] > -TIE and ci90[1] < TIE:
        verdict = "tie"
    elif ci95[1] < 0:
        verdict = "contradicted"
    else:
        verdict = "inconclusive"
    return {"n_pairs": n, "mean_diff_fatal": mean, "ci95": ci95, "ci90": ci90, "discordant_pairs": disc,
            "mean_preemptions": {str(b): pre[b] for b in ARMS}, "rate_matched": matched,
            "mechanism_share_fatal_at_bulk": mech,
            "mean_value": {str(b): sum(r["value"] for r in arm[b]) / n for b in ARMS},
            "mean_fatal": {str(b): sum(r["fatal_failures"] for r in arm[b]) / n for b in ARMS},
            "verdict": verdict, "sd_diff": sd,
            "secondary": {k: {str(b): statistics.fmean(r[k] for r in arm[b]) for b in ARMS}
                          for k in ("throughput", "cost_per_hr", "nodes", "bulk_events")}}


def close(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and set(a) == set(b) and all(close(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or a is None:
        return a == b
    return abs(a - b) <= TOL * max(1.0, abs(a), abs(b))


def run_checks(rows, analysis, pinned_digest=None):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("row count is 800 (400 seeds x 2 arms)", len(rows) == 800, f"{len(rows)} rows")
    add("every row has exactly the expected fields", all(set(r) == FIELDS for r in rows))
    keys = [(r.get("bulk_size"), r.get("seed")) for r in rows]
    add("no duplicate (bulk_size, seed)", len(set(keys)) == len(keys), f"{len(set(keys))} unique of {len(keys)}")
    for b in ARMS:
        got = sorted(s for (bb, s) in keys if bb == b)
        add(f"arm bulk_size {b} has seeds 1 to 400 exactly", got == SEEDS, f"{len(got)} seeds")
    add("arms are only 1 and 4", {k[0] for k in keys} == set(ARMS))
    add("rate is 0.25 in every row", all(r.get("rate") == RATE for r in rows))
    add("fatal_at_bulk <= fatal_failures in every row",
        all(0 <= r["fatal_at_bulk"] <= r["fatal_failures"] for r in rows if "fatal_at_bulk" in r))
    add("bulk 1 rows have 0 bulk events and 0 fatal_at_bulk",
        all(r.get("bulk_events") == 0 and r.get("fatal_at_bulk") == 0 for r in rows if r.get("bulk_size") == 1))
    add("counts are non-negative integers", all(isinstance(r.get(k), int) and r[k] >= 0 for r in rows
                                                for k in ("preemptions", "fatal_failures", "bulk_events", "fatal_at_bulk", "steps")))
    structural = all(c["ok"] for c in checks)
    rec = None
    if structural:
        rec = recompute(rows)
        for k in ("n_pairs", "mean_diff_fatal", "ci95", "ci90", "discordant_pairs", "mean_preemptions",
                  "rate_matched", "mechanism_share_fatal_at_bulk", "mean_value", "mean_fatal", "verdict"):
            add(f"analysis.json {k} matches recomputation", close(rec[k], analysis.get(k)),
                f"recomputed {rec[k]!r}, reported {analysis.get(k)!r}")
        add("analysis.json has no unexpected keys", set(analysis) == set(rec) - {"sd_diff", "secondary"})
    if pinned_digest is not None:
        d = canonical_digest(rows)
        add("order-independent row digest equals the pinned digest", d == pinned_digest, d)
    return checks, rec


def corruptions(rows, analysis):
    """Each returns (name, rows, analysis) with one planted error."""
    out = []
    r = copy.deepcopy(rows)  # reorder: swap the fatal counts of two bulk-4 seeds with different values
    b4 = sorted((x for x in r if x["bulk_size"] == 4), key=lambda x: x["seed"])
    j = next(i for i in range(1, len(b4)) if b4[i]["fatal_failures"] != b4[0]["fatal_failures"]
             and b4[i]["fatal_at_bulk"] <= b4[0]["fatal_failures"] and b4[0]["fatal_at_bulk"] <= b4[i]["fatal_failures"])
    b4[0]["fatal_failures"], b4[j]["fatal_failures"] = b4[j]["fatal_failures"], b4[0]["fatal_failures"]
    out.append(("reorder: swap fatal counts between two bulk-4 seeds", r, analysis))
    r = copy.deepcopy(rows)
    next(x for x in r if x["bulk_size"] == 4)["fatal_failures"] += 1
    out.append(("score change: one bulk-4 fatal count plus 1", r, analysis))
    r = copy.deepcopy(rows)
    next(x for x in r if x["bulk_size"] == 1 and x["seed"] == 400)["seed"] = 401
    out.append(("membership change: seed 400 in bulk 1 replaced by seed 401", r, analysis))
    r = copy.deepcopy(rows)
    out.append(("membership change: drop one row", [x for x in r if not (x["bulk_size"] == 4 and x["seed"] == 17)], analysis))
    r = copy.deepcopy(rows)
    next(x for x in r if x["bulk_size"] == 1)["bulk_size"] = 4
    out.append(("label flip: one bulk-1 row relabelled bulk 4", r, analysis))
    a = copy.deepcopy(analysis)
    a["verdict"] = "tie"
    out.append(("label flip: verdict supported changed to tie", copy.deepcopy(rows), a))
    a = copy.deepcopy(analysis)
    a["mean_diff_fatal"] = analysis["mean_diff_fatal"] + 0.01
    out.append(("score change: reported primary endpoint plus 0.01", copy.deepcopy(rows), a))
    return out


def main(rows_rel="results/extension/rows.jsonl", analysis_rel="results/extension/analysis.json",
         out_rel="results/extension-validation.json"):
    rows_p, an_p = os.path.join(PKG, rows_rel), os.path.join(PKG, analysis_rel)
    with open(rows_p) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    with open(an_p) as f:
        analysis = json.load(f)
    digest = canonical_digest(rows)
    checks, rec = run_checks(rows, analysis, pinned_digest=digest)
    # seal hashes recomputed here with hashlib, against results/freeze.json
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)
    bad = [p for p, h in seal["files"].items() if sha256(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files match results/freeze.json sha256", "ok": not bad,
                   "detail": f"{len(seal['files']) - len(bad)} of {len(seal['files'])} match"})
    passed = all(c["ok"] for c in checks)
    ctests = []
    for name, r, a in corruptions(rows, analysis):
        cc, _ = run_checks(r, a, pinned_digest=digest)
        failed = [c["name"] for c in cc if not c["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    result = {"validator": "validate/validate_extension.py",
              "label": "separately implemented local validation",
              "inputs": {rows_rel: sha256(rows_p), analysis_rel: sha256(an_p)},
              "rows_canonical_sha256": digest,
              "passed": passed, "checks": checks, "corruption_tests": ctests,
              "recomputed": {"primary_endpoint": rec["mean_diff_fatal"] if rec else None,
                             **({k: v for k, v in rec.items() if k != "mean_diff_fatal"} if rec else {})}}
    out_p = os.path.join(PKG, out_rel)
    with open(out_p, "x") as f:
        json.dump(result, f, indent=1)
    print(f"passed={passed} checks_ok={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions_rejected={sum(t['rejected'] for t in ctests)}/{len(ctests)}")
    return 0 if passed and all(t["rejected"] for t in ctests) else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
