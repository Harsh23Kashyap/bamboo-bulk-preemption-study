# validate

`validate_extension.py` is stdlib only and imports nothing from `src/` or `scripts/`. It recomputes every field of `results/extension/analysis.json` from the rows and `PROTOCOL.md` (24 checks) and rejects 7 deliberately corrupted inputs.

Run from the package root: `python3 -B validate/validate_extension.py results/extension/rows.jsonl results/extension/analysis.json <new output file>`. Expected last line: `passed=True checks_ok=24/24 corruptions_rejected=7/7`.
