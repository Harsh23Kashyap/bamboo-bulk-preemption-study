# Baseline fidelity

Written 2026-12-01 before the baseline ran. Verdict appended after.

## Reported

Table 3a, page 11 of the NSDI 2023 paper: means over 1,000 simulations per hourly preemption rate, BERT-large trained to completion.

| Rate | Preemptions | Fatal failures | Nodes | Throughput | Cost ($/hr) | Value |
|---|---|---|---|---|---|---|
| 0.01 | 8.50 | 0.06 | 45.18 | 87.99 | 41.11 | 2.10 |
| 0.05 | 48.15 | 0.23 | 43.65 | 76.35 | 39.73 | 1.90 |
| 0.10 | 99.77 | 0.29 | 41.69 | 72.12 | 37.94 | 1.88 |
| 0.25 | 276.52 | 1.04 | 35.80 | 60.12 | 32.58 | 1.82 |
| 0.50 | 709.83 | 5.98 | 26.96 | 40.37 | 24.53 | 1.59 |

The authors release the simulator but no simulator outputs, logs or table files, so this is a rerun of the released code, not a released-output replay.

## Ours

- Code: released simulator at commit 80809293, called through src/bulk_sim.py with bulk_size 1, which runs the released event generator unchanged. Settings copied from api.py simulate(): start_hour 0, generate_addition_probabilities True, model BERT.
- Seeds: development slice 900001 to 900100, 100 per rate (500 runs), not the paper's 1,000 and not the 1 to 10,000 range in the released generate_table(). Seeds 1 to 10,000 are kept out of development use.
- Start date: simulate() takes the current UTC date, but only the hour (fixed at 0) indexes the probability tables, so the date does not change results.
- Python 3.13.14 (uv), standard library only.

## Tolerance

Stated before running.

1. Ordering (primary): across the 5 rates, mean preemptions and mean fatal failures increase from 0.01 to 0.50, and mean nodes, throughput and cost decrease. Value at 0.50 is below value at 0.01.
2. Level (secondary): mean preemptions per rate within 25% of the table value; mean value per rate within 25% of the table value. The one-seed probe (value 3.94 at 0.01 against 2.10 reported) suggests the level check may fail; a level failure with the ordering intact is recorded as a discrepancy, not as a failed baseline, because the extension compares two arms of the same simulator.
3. A failed ordering check stops the extension.

## Verdict

Run 2026-12-01, actual local execution: 500 runs (5 rates x 100 dev seeds) in 8.4 s wall on 14 processes, through prt heavy. Rows in results/baseline-dev/rows.jsonl, means and standard deviations in results/baseline-dev/summary.json. No gzip receipt was written for this run; the console output is the summary.json means.

| Rate | Preemptions (ours / paper) | Fatal failures | Nodes | Throughput | Cost ($/hr) | Value |
|---|---|---|---|---|---|---|
| 0.01 | 5.01 / 8.50 | 0.05 / 0.06 | 44.13 / 45.18 | 149.52 / 87.99 | 40.15 / 41.11 | 3.68 / 2.10 |
| 0.05 | 26.43 / 48.15 | 0.11 / 0.23 | 42.64 / 43.65 | 136.58 / 76.35 | 38.80 / 39.73 | 3.49 / 1.90 |
| 0.10 | 54.44 / 99.77 | 0.16 / 0.29 | 40.56 / 41.69 | 131.54 / 72.12 | 36.91 / 37.94 | 3.54 / 1.88 |
| 0.25 | 142.65 / 276.52 | 0.39 / 1.04 | 35.13 / 35.80 | 115.25 / 60.12 | 31.97 / 32.58 | 3.57 / 1.82 |
| 0.50 | 342.22 / 709.83 | 2.65 / 5.98 | 26.59 / 26.96 | 82.41 / 40.37 | 24.19 / 24.53 | 3.34 / 1.59 |

- Ordering check: pass. Preemptions and fatal failures rise at every step from 0.01 to 0.50 (5 of 5 rates); nodes, throughput and cost fall at every step; value at 0.50 (3.34) is below value at 0.01 (3.68). Value is not monotone in between (3.49 at 0.05, 3.57 at 0.25), which the paper's table is (2.10 to 1.59); our tolerance only required the end points.
- Level check: fail for preemptions (ours are 48% to 59% of the table, 5 of 5 rates outside 25%) and value (ours are 175% to 210% of the table, 5 of 5 outside 25%). Within 5% for nodes (5 of 5), cost (5 of 5) and mean interval between preemptions (0.448, 0.227, 0.100, 0.059 hr against 0.44, 0.23, 0.10, 0.06).
- Reading of the discrepancy: per-hour quantities match, per-run totals are about half, and throughput is 1.70x to 2.04x the table. That pattern fits the released BERT step-time constants being faster than those used for Table 3a, so a run finishes in about half the simulated hours and meets about half the preemptions. It agrees with the on-demand value from the code constants (1.72) being 1.56x the 1.1 stated in the text. Not confirmed: the paper does not give the constants.
- Decision: proceed. The extension compares two arms of the same released simulator, so the level gap does not bias the comparison, but absolute fatal-failure counts from this package must not be compared with Table 3a. The control-arm fatal-failure level at rate 0.25 (0.39 per run, not 1.04) sets the power calculation.

## Discriminating-power check

On the dev slice at rate 0.25, bulk_size 1: mean fatal failures 0.39, standard deviation 0.827, 100 runs, 25 of 100 runs with at least one fatal failure. The treatment arm was not run on the dev slice (only 20 test seeds, see results/exposure-ledger.md), so its spread is assumed at 1.5x the control's, and pairing by seed is ignored for planning: SD of the paired difference taken as sqrt(0.827^2 + 1.24^2) = 1.49.

- 95% CI half-width on the mean difference at n pairs: 1.96 x 1.49 / sqrt(n). Floor 0.15 needs n >= 380; chosen n = 400.
- Minimum detectable difference at n = 400, two-sided alpha 0.05, power 0.8: 2.80 x 1.49 / 20 = 0.21 fatal failures per run, below the 0.3 margin.
- Tie: 90% CI half-width at n = 400 is 1.645 x 1.49 / 20 = 0.12, inside the 0.15 equivalence margin, so a tie can be declared.
- Ordering: the dev slice already shows the paper's ordering in the control arm. Design kept; no change needed before the seal.
