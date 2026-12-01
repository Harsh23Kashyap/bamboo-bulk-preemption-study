# scripts

- `run_baseline.py <new dir>`: the 100-seed development slice (seeds 900001 to 900100) at the 5 Table 3a rates. Refuses to write into an existing rows file.
- `run_extension.py`: the sealed run, bulk size 1 and 4, rate 0.25, seeds 1 to 400. Checks the seal first and refuses to overwrite `results/extension`. `--child <new dir>` runs both arms into a new folder (used for the clean rerun).

Run from the package root with `environment/.venv/bin/python`. Both are sealed in `PROTOCOL.md`.
