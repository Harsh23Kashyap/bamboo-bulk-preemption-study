"""Sealed extension run: bulk_size 1 versus 4 at rate 0.25, seeds 1 to 400 (PROTOCOL.md)."""
import json
import math
import multiprocessing
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

RATE = 0.25
ARMS = (1, 4)
SEEDS = range(1, 401)
MARGIN = 0.3
TIE = 0.15
MIN_DISCORDANT = 30


def analyse(rows):
    by = {(r["bulk_size"], r["seed"]): r for r in rows}
    diffs = [by[(4, s)]["fatal_failures"] - by[(1, s)]["fatal_failures"] for s in SEEDS]
    n = len(diffs)
    mean = statistics.mean(diffs)
    se = statistics.stdev(diffs) / math.sqrt(n)
    ci95 = (mean - 1.96 * se, mean + 1.96 * se)
    ci90 = (mean - 1.645 * se, mean + 1.645 * se)
    discordant = sum(1 for d in diffs if d != 0)
    arm = {b: [by[(b, s)] for s in SEEDS] for b in ARMS}
    pre = {b: statistics.mean(r["preemptions"] for r in arm[b]) for b in ARMS}
    rate_matched = abs(pre[4] - pre[1]) / pre[1] < 0.05
    fatal4 = sum(r["fatal_failures"] for r in arm[4])
    mech = sum(r["fatal_at_bulk"] for r in arm[4]) / fatal4 if fatal4 else None
    if not rate_matched or discordant < MIN_DISCORDANT:
        verdict = "inconclusive"
    elif ci95[0] > 0 and mean >= MARGIN:
        verdict = "supported"
    elif ci90[0] > -TIE and ci90[1] < TIE:
        verdict = "tie"
    elif ci95[1] < 0:
        verdict = "contradicted"
    else:
        verdict = "inconclusive"
    return {
        "n_pairs": n, "mean_diff_fatal": mean, "ci95": ci95, "ci90": ci90, "discordant_pairs": discordant,
        "mean_preemptions": pre, "rate_matched": rate_matched, "mechanism_share_fatal_at_bulk": mech,
        "mean_value": {b: statistics.mean(r["value"] for r in arm[b]) for b in ARMS},
        "mean_fatal": {b: statistics.mean(r["fatal_failures"] for r in arm[b]) for b in ARMS},
        "verdict": verdict,
    }


def child(out_dir):
    from bulk_sim import run_one
    jobs = [(RATE, s, b) for b in ARMS for s in SEEDS]
    rows = []
    with integrity.open_new(os.path.join(out_dir, "rows.jsonl")) as f, multiprocessing.Pool(14) as pool:
        for i, row in enumerate(pool.imap_unordered(run_one, jobs), 1):
            rows.append(row)
            f.write(json.dumps(row) + "\n")
            if i % 100 == 0:
                integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), {"done": i, "of": len(jobs)})
    with integrity.open_new(os.path.join(out_dir, "analysis.json")) as f:
        json.dump(analyse(rows), f, indent=1)


def main(out_rel="results/extension"):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    import bulk_sim
    sim_path = os.path.join(bulk_sim.BAMBOO_DIR, "project_pactum", "simulation", "simulator.py")
    if integrity.sha256_file(sim_path) != bulk_sim.SIMULATOR_SHA256:
        sys.exit(f"simulator.py does not match the pinned sha256: {sim_path}")
    out_dir = os.path.join(PKG, out_rel)
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    rec = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "--child", out_dir],
                                     os.path.join(out_dir, "receipt.json.gz"), timeout=1800)
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": rec["returncode"], "seconds": rec["seconds"],
                   "outputs": [f"{out_rel}/rows.jsonl", f"{out_rel}/analysis.json", f"{out_rel}/receipt.json.gz"]}, f, indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--child":
        child(sys.argv[2])
    else:
        main(*sys.argv[1:])
