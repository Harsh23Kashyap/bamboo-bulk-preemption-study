# Environment

Fresh machine setup:

1. Install uv (https://docs.astral.sh/uv/) and Python 3.12 or later.
2. Clone the simulator at the pinned commit next to this package's parent folders, at ../../cache/repos/bamboo relative to the package root, or set BAMBOO_DIR to its path:
   `git clone https://github.com/uclasystem/bamboo && git -C bamboo checkout 80809293289419d40a870b4a9ccb8df0082ce3fb`
3. From this folder: `uv sync` (installs pytest 8.3.4 from uv.lock into .venv).
4. Tests: `cd ../tests && ../environment/.venv/bin/python -m pytest -q`.
5. Baseline dev slice: `../environment/.venv/bin/python ../scripts/run_baseline.py results/<new-dir>` from the package root. It refuses to write into an existing rows file.

The simulator uses only the Python standard library. No GPU, no network at run time, no credentials.
