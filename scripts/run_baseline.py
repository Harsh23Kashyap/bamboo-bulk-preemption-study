"""Baseline on the development slice: released model (bulk_size 1), the 5 Table 3a rates."""
import json
import multiprocessing
import os
import statistics
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
from bulk_sim import run_one  # noqa: E402

RATES = [0.01, 0.05, 0.10, 0.25, 0.50]
DEV_SEEDS = range(900_001, 900_101)
FIELDS = ["preemptions", "interval_hr", "life_hr", "fatal_failures", "nodes", "throughput", "cost_per_hr", "value"]


def main(out_dir):
    out_dir = os.path.join(PKG, out_dir)
    rows_path = os.path.join(out_dir, "rows.jsonl")
    jobs = [(r, s, 1) for r in RATES for s in DEV_SEEDS]
    t0 = time.time()
    with integrity.open_new(rows_path) as f, multiprocessing.Pool(14) as pool:
        rows = []
        for row in pool.imap_unordered(run_one, jobs):
            rows.append(row)
            f.write(json.dumps(row) + "\n")
    summary = {"seeds": [DEV_SEEDS.start, DEV_SEEDS.stop - 1], "runs": len(rows), "seconds": round(time.time() - t0, 1),
               "means": {}, "sd": {}}
    for r in RATES:
        sub = [x for x in rows if x["rate"] == r]
        summary["means"][str(r)] = {k: round(statistics.mean(x[k] for x in sub), 3) for k in FIELDS}
        summary["sd"][str(r)] = {k: round(statistics.stdev(x[k] for x in sub), 3) for k in FIELDS}
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary["means"], indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/baseline-dev")
