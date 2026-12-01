# Gap

## Demonstrated

Bamboo (NSDI 2023) shows, in an offline event simulator, that BERT-large pipeline training on 48 spot nodes with redundant computation keeps a mean value (samples per second per dollar per hour) of 2.10 to 1.59 across hourly preemption rates of 0.01 to 0.50, with 0.06 to 5.98 fatal failures per run (Table 3a, 1,000 runs per rate). Assumptions in the released simulator (project_pactum/simulation/simulator.py, commit 80809293): every running node is preempted independently with the same hourly probability, at a uniform time inside the hour; creation probabilities per hour are drawn at random per seed; zones are not modelled.

## Reproducible here

The simulator is standard-library Python under MIT. A one-seed probe ran in 0.21 to 0.23 s per run on this laptop, so the 5 rates of Table 3a can be rerun on a development slice in seconds and on 1,000 seeds per rate in about 2 minutes on 14 cores. No GPU result (Table 2) is reproducible here.

## Weakness

Redundant computation recovers one lost node per pipeline neighbour pair. A fatal failure happens when a node and the node that holds its redundant shard are both lost before reconfiguration (simulate_spot_instance_remove). The paper states that most concurrent preemptions come from one allocation group, yet the simulator draws every node's preemption independently, so it never produces simultaneous multi-node preemptions. Table 3a therefore measures the failure model that redundant computation handles best, and its fatal-failure counts are a lower bound for bulk preemption at the same per-node rate.

## Prior work

The paper itself places consecutive pipeline stages in different zones to lower the chance that one allocation-group event removes neighbours (section 6.5, skimmed), and Table 3b varies pipeline depth, not preemption correlation. The simulator has no zone model and no bulk event. No later work was searched at quick depth; the closest related system met in the reading is the checkpoint-based baseline the paper compares against in section 6.3.

## Outcomes

- Useful: at the same per-node hourly rate, grouping preemptions into simultaneous bulk events raises mean fatal failures per run by more than the stated margin, and lowers value.
- Tie: the difference in mean fatal failures sits inside the equivalence margin, meaning independent draws are an adequate stand-in for bulk events in this simulator.
- Failure: the extension cannot hold the per-node rate equal between arms (checked by mean preemptions per run), or the baseline does not reproduce the reported ordering, in which case the comparison is reported as inconclusive.
