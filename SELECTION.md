# Paper selection

Speed-first shortlist of 2 candidates, checked in order. The first that passes the feasibility gate is chosen. Checked 2026-12-01.

## Candidate 1: DRust (OSDI 2024)

- Title: DRust: Language-Guided Distributed Shared Memory with Fine Granularity, Full Transparency, and Ultra Efficiency
- Venue and year: USENIX OSDI 2024
- Authors: Haoran Ma, Yifan Qiao, Shi Liu, Shan Yu, Yuanjiang Ni, Qingda Lu, Jiesheng Wu, Yiying Zhang, Miryung Kim, Harry Xu. Xu is last author, affiliation UCLA (from the paper's author block).
- Open-access PDF: https://web.cs.ucla.edu/~harryxu/papers/drust-osdi24.pdf
- Code: https://github.com/uclasystem/DRust, license GPL-3.0 (LICENSE file read)
- Data: application benchmarks, no released dataset needed
- Feasibility gate
  - Authorship: pass
  - Access: pass
  - Artifact: pass (code released, GPL-3.0)
  - Data: pass
  - Compute fit: fail. The evaluation uses a cluster of servers with 40 Gbps Mellanox ConnectX-3 InfiniBand adapters (paper, evaluation setup), a Rust runtime built from source, and results reported as throughput and speedup, which are wall-clock claims.
  - Scale: fail. The effect is cross-server coherence traffic; it does not exist on one laptop.
- Gate result: fail. Not scored.

## Candidate 2: Bamboo (NSDI 2023)

- Title: Bamboo: Making Preemptible Instances Resilient for Affordable Training of Large DNNs
- Venue and year: USENIX NSDI 2023
- Authors: John Thorpe, Pengzhan Zhao, Jonathan Eyolfson, Yifan Qiao, Zhihao Jia (CMU), Minjia Zhang (Microsoft Research), Ravi Netravali (Princeton), Guoqing Harry Xu. Xu is last author, affiliation UCLA (from the paper's author block).
- Open-access PDF: https://web.cs.ucla.edu/~harryxu/papers/bamboo-nsdi23.pdf
- Code: https://github.com/uclasystem/bamboo, commit 80809293289419d40a870b4a9ccb8df0082ce3fb, MIT license (LICENSE file read, "Copyright (c) 2022 UCLASystem")
- Data: the simulator generates preemption events from per-hour probabilities; two recorded spot traces (traces/p3-trace.csv, 344 lines; traces/g4dn-trace.csv, 153 lines) ship in the same MIT repo.
- Feasibility gate
  - Authorship: pass
  - Access: pass
  - Artifact: pass. The simulator (project_pactum/simulation/simulator.py, 1,110 lines; api.py, 169 lines) imports only the Python standard library.
  - Data: pass (generated in code, plus public traces)
  - Compute fit: pass. A one-seed probe per preemption rate (3 runs) took 0.21 to 0.23 s each on this laptop. Table 3a needs 5 rates x 1,000 seeds = 5,000 runs, about 1,150 CPU seconds single core, about 2 minutes on 14 cores; a clean rerun doubles that. Well under the 30-minute budget. No GPU, no build, no pip install for the simulation path.
  - Scale: pass. Table 3a reports counts (preemptions, fatal failures, active nodes) and derived throughput, cost and value in simulated time, so the result does not depend on this machine's speed.
- Substance scores
  - Scientific value: 21 of 30. The simulation is the paper's evidence that value stays stable from 1% to 50% hourly preemption.
  - Centrality: 15 of 25. Table 3a supports the main claim but is secondary to the EC2 runs in Table 2.
  - Headroom: 15 of 20. The simulator holds the preemption rate constant per run and draws creation probabilities at random; correlated (zone-level, bulk) preemption is the case redundant computation cannot cover, so that is a clear place to probe.
  - Scale invariance: 13 of 15. Counts in simulated time do not change with host speed.
  - Application and fit: 7 of 10. Systems for affordable ML training, one of the two focus areas on Xu's homepage.
  - Total: 71 of 100.
- Gate result: pass.

## Chosen paper

Chosen paper: Bamboo (NSDI 2023), reproducing Table 3a (simulation of BERT-large training until completion under 5 preemption probabilities, 1,000 runs each). It is the first of the 2 candidates that passes the gate, its code is MIT-licensed standard-library Python, and the result is a count and cost table rather than a timing claim.
