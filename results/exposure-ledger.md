# Exposure ledger

What has been run and looked at before the seal. Seeds 1 to 400 at rate 0.25 (the evaluation cohort) have not been run in either arm.

| Date | What | Seeds | Rates | bulk_size | Looked at |
|---|---|---|---|---|---|
| 2026-12-01 | Feasibility probe (stage 1) | 1 per rate | 0.01, 0.10, 0.50 | 1 (released code path) | preemptions, fatal failures, value |
| 2026-12-01 | Baseline dev slice | 900001 to 900100 | 0.01, 0.05, 0.10, 0.25, 0.50 | 1 | all means and SDs in summary.json |
| 2026-12-01 | Unit test, released vs wrapper equality | 7 | 0.25 | 1 | equality only |
| 2026-12-01 | Unit test, bulk events and rate match | 900201 to 900220 | 0.25 | 1 and 4 | pass or fail of the assertions only (bulk events > 0, preemption means within 25%); fatal failures not printed or read |
