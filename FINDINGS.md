# Findings: bulk preemption in the released Bamboo simulator

Bamboo (NSDI 2023) handles spot preemptions with redundant computation and reports its fatal-failure counts from an offline simulator (Table 3a). The released simulator preempts each node independently. This package asks what happens to fatal failures in that same simulator when preemptions come in simultaneous groups of 4 nodes at the same per-node hourly rate.

## Primary result

At an hourly preemption rate of 0.25, over 400 seeds run in both arms, bulk preemption in groups of 4 raised fatal failures by 10.89 per run on average (paired difference, bulk 4 minus bulk 1; 95% CI 10.51 to 11.28; 90% CI 10.57 to 11.22). The pre-registered target was a difference of at least 0.3 with the 95% lower bound above 0. That target was met, and the sealed analysis returned the verdict supported. Label: actual local execution, confirmed by a separately implemented local validation and a clean rerun.

## Control beside it

- Fatal failures per run: 0.52 in the control (the released independent model, bulk size 1) and 11.41 with bulk size 4.
- Runs with at least one fatal failure: 148 of 400 in the control and 400 of 400 with bulk size 4.
- The bulk-4 arm had more fatal failures than the control on 400 of 400 seeds. The discordant-pair floor was 30.
- Rate match: mean preemptions per run were 143.29 in the control and 150.13 with bulk size 4. That is a 4.8% difference against the 5% limit, so it passed, but narrowly.
- Mechanism check: 99.6% of bulk-4 fatal failures fell at the exact timestamp of a bulk event. The prediction was at least 50%.
- Secondary means, control then bulk 4: value 3.554 and 3.367; throughput 115.5 and 109.6; cost per hour 32.07 and 31.92; nodes 35.25 and 35.07; bulk events per run 0 and 34.06.

## Checks

- Validation: a separate stdlib validator recomputed every field of the analysis from the 800 rows and the protocol. It passed 24 of 24 checks and rejected 7 of 7 deliberately corrupted inputs.
- Clean rerun: both arms were rerun into a new directory with no bytecode reuse. 800 of 800 rows matched by bulk size and seed, and analysis.json came out byte-identical.

## What failed

- Baseline level check against Table 3a. On a 100-seed development slice at the 5 Table 3a rates (500 runs), mean preemptions per run were 48% to 59% of the table and mean value was 175% to 210% of it, at 5 of 5 rates. Nodes, cost per hour and the mean interval between preemptions were within 5% at 5 of 5 rates, and the ordering across rates held. This is a difference in setup, not a claim that the paper is wrong. The pattern fits the released BERT step-time constants being faster than the ones behind Table 3a, so a run ends in about half the simulated hours. The paper does not give its constants, so this is unconfirmed.
- Precision: the 95% CI half-width came out at about 0.39, wider than the 0.15 planned for declaring a tie, because the effect and its spread were far larger than the planning SD assumed. The supported verdict does not depend on that floor, since the lower bound (10.51) is far above the 0.3 target.

## Limits

- The result covers the released simulator only. Nothing here is measured on EC2 or on a real spot trace.
- Groups of 4 are drawn at random each hour. The paper places consecutive pipeline stages in different zones to guard against allocation-group preemptions (section 6.5). This package does not model zones, so it does not test that placement rule, and it likely overstates fatal failures for a zone-aware deployment.
- One rate (0.25), one bulk size (4), one model (BERT). Absolute fatal-failure counts here must not be compared with Table 3a because of the level gap above.

## Unrun

- Full 1,000-seed baseline at the 5 Table 3a rates. Only the 100-seed development slice ran.
- Zone-aligned bulk preemption with and without cross-zone stage placement, replay of the released spot traces, and the on-demand reference check.
