# Substance

## What an expert learns

In the released Bamboo simulator at rate 0.25, the low fatal-failure count comes almost entirely from independent per-node preemption: random simultaneous groups of 4 at a matched per-node rate raise fatal failures from 0.52 to 11.41 per run (paired difference 10.89, 95% CI 10.51 to 11.28, 400 seeds), with 99.6% of them at a bulk event.

## Strongest objection

The groups are random, while the paper places consecutive pipeline stages in different zones precisely so that one allocation-group event does not remove neighbours (section 6.5). With zone-aligned groups and that placement rule, most bulk events would miss neighbour pairs, so this result is an upper bound for an unprotected deployment, not an estimate for Bamboo as deployed. The simulator also runs about twice as fast as the one behind Table 3a, so absolute counts are not comparable with the paper.

## Auditor verdict


Accept. 14 of 14 claims trace to evidence (AUDIT.md), separation and privacy scans pass, no ethics concern (simulation only, no people or live systems). The random-group limit is stated on the site, in FINDINGS.md and in the email, so the result reads as an upper bound for an unprotected deployment, which is what it is. Not thin: one sealed, validated and rerun extension with a clear mechanism check.
