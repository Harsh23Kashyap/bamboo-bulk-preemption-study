# Ideas

## Candidates

1. Bulk preemption at a matched per-node rate. Partition running nodes at random into groups of size b each hour; each group is preempted together with the hourly probability p at one shared time. b = 1 is the released model. Measures how much of Table 3a's low fatal-failure count comes from the independence assumption.
2. Zone-aligned bulk preemption. Same as idea 1 but groups follow a zone assignment, with and without the paper's rule of placing consecutive stages in different zones. Tests the placement rule directly. Needs a zone model added to the coordinate assignment, more code than the time box allows.
3. Trace replay. Run the simulator on the two released spot traces (p3, g4dn) and compare value with the constant-rate Table 3a rows of similar mean rate. The paper names constant probability as a simplification.
4. On-demand reference check. The text gives on-demand value 1.1 while the simulator constants give 264 / 2.51 / (20 x 3.06) = 1.72; recompute whether "always above on-demand" holds under the code's own constants.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Bamboo itself: its section 6.5 (skimmed) argues for cross-zone placement against allocation-group preemptions, but its simulator never generates simultaneous preemptions, so idea 1 is not tested there as far as the pages read show.

## Chosen hypothesis

Idea 1. Mechanism: a fatal failure needs a node and its redundancy holder to be lost before reconfiguration. Independent uniform draws spread losses across the hour, leaving time to reconfigure between them; a bulk event of size b removes b nodes at one instant, and with 8 to 15 stages per pipeline a random group of 4 out of about 48 nodes often contains a neighbour pair. Prediction at p = 0.25: mean fatal failures per run with b = 4 exceeds b = 1 by at least 0.3, mean preemptions per run differ by under 5%, and value with b = 4 is lower. These outcomes can be told apart: an increase above the margin supports the mechanism, a difference inside the equivalence margin is a tie, and a decrease contradicts it.
