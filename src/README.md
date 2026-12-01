# src

`bulk_sim.py` wraps the released Bamboo simulator without editing it. With bulk size 1 it runs the released independent model; with bulk size 4 it groups preemptions into simultaneous events of 4 nodes at a matched per-node rate. The simulator path comes from `BAMBOO_DIR` (default `../../cache/repos/bamboo` from the package root) and its sha256 is checked by the runners. Sealed in `PROTOCOL.md`; do not edit.

Tests: `cd ../tests && ../environment/.venv/bin/python -m pytest -q`
