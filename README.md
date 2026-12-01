# Grouped spot preemptions in the released Bamboo simulator

An independent study of Bamboo (NSDI 2023). Bamboo trains large models on spot instances by running redundant computation so that one lost node does not stop training. The paper reports fatal-failure counts from an offline simulator (Table 3a). The released simulator preempts every node independently. This project asks one question of that same simulator.

## Question

At the same per-node hourly preemption rate, do preemptions that arrive in simultaneous groups of 4 nodes raise fatal failures per training run compared with independent per-node preemptions?

## Finding

At an hourly rate of 0.25, over 400 seeds run in both arms:

- Control (the released independent model, bulk size 1): 0.52 fatal failures per run; 148 of 400 runs had at least one.
- Groups of 4: 11.41 fatal failures per run; 400 of 400 runs had at least one.
- Paired difference, groups of 4 minus control: 10.89 (95% CI 10.51 to 11.28). The pre-registered target (at least 0.3, 95% lower bound above 0) was met.
- 99.6% of the grouped-run fatal failures fell at the timestamp of a group event.
- Mean preemptions per run were 143.29 and 150.13, a 4.8% gap against the 5% rate-match limit. It passed, narrowly.

## What was reproduced, extended and built

- Reproduced: a 100-seed development slice at the 5 Table 3a rates (500 runs). The ordering across rates held and nodes, cost per hour and the mean interval between preemptions were within 5% at 5 of 5 rates. The level check failed: preemptions per run were 48% to 59% of the table and value was 175% to 210% of it. A likely cause is faster step-time constants in the released code; this is not confirmed.
- Extended and measured: a bulk-preemption wrapper around the unmodified simulator (`src/bulk_sim.py`), sealed in `PROTOCOL.md` before any extension seed ran, then run once, validated by a separate script and rerun clean with identical rows.
- Application: a static site in `website/` with a seed bench (pick a seed, compare two, export a case file that a checker ties back to the sealed rows) and one histogram over 400 seeds per arm.

## Run it

Setup (Python 3.12 or later, uv, the simulator at commit 80809293): see `environment/README.md`.

- Tests: `cd tests && ../environment/.venv/bin/python -m pytest -q`
- Validator on the saved rows: `python3 -B validate/validate_extension.py results/extension/rows.jsonl results/extension/analysis.json <new output file>`
- Extension run (about 35 seconds on 14 cores): `environment/.venv/bin/python scripts/run_extension.py`. It refuses to overwrite `results/extension`.
- Clean rerun into a new folder: `environment/.venv/bin/python -B -s scripts/run_extension.py --child results/<new folder>`
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`

## Evidence labels

- actual local execution: the extension run and the baseline development slice.
- separately implemented local validation: `validate/validate_extension.py`, which imports nothing from `src/` or `scripts/`.
- clean rerun: `results/rerun-clean`, compared row by row in `results/rerun.json`.

## Limits

- Released simulator only. Nothing is measured on EC2 or on a real spot trace.
- Groups are drawn at random each hour. The paper places consecutive pipeline stages in different zones (section 6.5); zones are not modelled here, so this result is an upper bound for a deployment without that placement, not an estimate for Bamboo as deployed.
- One rate (0.25), one group size (4), one model (BERT). Absolute counts must not be compared with Table 3a because of the level gap above.
- Not run: the full 1,000-seed baseline, zone-aligned groups, trace replay.

## Licenses and credits

Our code is MIT (`LICENSE`). The Bamboo simulator (MIT, Copyright (c) 2022 UCLASystem) is imported at run time and not copied here. See `THIRD_PARTY_NOTICES.md` and `DATA_AND_LICENSES.md`.

Built by Harsh Kashyap.

An independent study of Bamboo (NSDI 2023); not affiliated with or endorsed by its authors.
