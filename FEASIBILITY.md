# Feasibility

Checked 2026-12-01 on an Apple M4 Pro laptop, 14 cores, macOS (Darwin 25.6.0).

## Tools

- Python 3.13.14, selected by uv 0.11.31 (Homebrew) from environment/pyproject.toml (requires-python >= 3.12).
- pytest 8.3.4 (dev group). The simulator itself needs only the standard library.
- Lockfile: environment/uv.lock (6 packages resolved).

## Install commands actually used

```
cd environment
uv lock
uv sync
```

## Pinned inputs

Bamboo repository https://github.com/uclasystem/bamboo, commit 80809293289419d40a870b4a9ccb8df0082ce3fb, MIT, cloned into the shared cache at cache/repos/bamboo and imported from there (not copied into the package).

| File | sha256 |
|---|---|
| project_pactum/simulation/simulator.py | 0e0b1fdcf91eeb13224a395854856eb8982ac459b1dbba825aac2715a3c2c17d |
| project_pactum/simulation/api.py | 1243aacd2c6c2431d0d4ed43ed634ae18293618aefd41b567bc219f350134503 |
| project_pactum/__init__.py | fc41bca99a24f19b9233e7e61ccbe473ec148aeff166bea8944b7e6d65a09197 |
| project_pactum/version.py | 02cb62a050c09d0511e362f3299c38329eb2e04b02bef90472eaefc3a1ac5ffc |
| VERSION | 2715b3881f80c0637663ea53a219a6449e4309bfda61ca19304b64957c02c314 |
| LICENSE | f307215b25e506019c92b664c557f42bd987b4d3181e1f2bd1a5d25578e419c9 |

The extension runner refuses to start if simulator.py does not match its sha256. Importing project_pactum runs the repository's version.sh (read: it reads VERSION and calls git describe; no network, no writes).

## Preflight results

- Unit tests: 5 of 5 pass (tests/test_bulk_sim.py), including field-for-field equality of the Result from the wrapper with bulk_size 1 and from the released Simulator on seed 7 at rate 0.25.
- Baseline dev slice: 500 runs in 8.4 s wall on 14 processes (actual local execution).
- Extension cost estimate: 800 runs (2 arms x 400 seeds) at rate 0.25. Dev runs at 0.25 took about 0.17 CPU seconds each (82.6 CPU s over 500 runs of mixed rates), so about 2 to 3 minutes CPU, under 30 s wall. Estimate, not measured on the extension.
- Disk: package working data under 5 MB.
