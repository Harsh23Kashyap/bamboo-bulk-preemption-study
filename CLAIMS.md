# Claims

Every sentence and number planned for the site and the email. Evidence paths are relative to this package.

- C1 (actual local execution). At an hourly preemption rate of 0.25, over 400 seeds, bulk preemption in groups of 4 raised fatal failures by 10.89 per run on average (95% CI 10.51 to 11.28). Evidence: results/extension/analysis.json#/mean_diff_fatal, results/extension/analysis.json#/ci95, results/extension/analysis.json#/n_pairs.
- C2 (actual local execution). The pre-registered target was at least 0.3 with the 95% lower bound above 0; the verdict was supported. Evidence: PROTOCOL.md, results/extension/analysis.json#/verdict.
- C3 (actual local execution). Fatal failures per run were 0.52 in the control (independent preemption) and 11.41 with groups of 4. Evidence: results/extension/analysis.json#/mean_fatal.
- C4 (actual local execution). 148 of 400 control runs and 400 of 400 bulk runs had at least one fatal failure. Evidence: results/extension/rows.jsonl.
- C5 (actual local execution). Bulk preemption gave more fatal failures than the control on 400 of 400 seeds. Evidence: results/extension/analysis.json#/discordant_pairs, results/extension/rows.jsonl.
- C6 (actual local execution). Mean preemptions per run were 143.29 and 150.13, a 4.8% difference against a 5% limit. Evidence: results/extension/analysis.json#/mean_preemptions, results/extension/analysis.json#/rate_matched.
- C7 (actual local execution). 99.6% of bulk fatal failures fell at the exact time of a bulk event. Evidence: results/extension/analysis.json#/mechanism_share_fatal_at_bulk.
- C8 (actual local execution). Mean value fell from 3.554 to 3.367 and throughput from 115.5 to 109.6. Evidence: results/extension/analysis.json#/mean_value, results/extension/rows.jsonl.
- C9 (separately implemented local validation). A separate validator passed 24 of 24 checks and rejected 7 of 7 corrupted inputs. Evidence: results/extension-validation.json.
- C10 (clean rerun). A clean rerun reproduced 800 of 800 rows exactly. Evidence: results/rerun.json#/rows_compared, results/rerun.json#/matched.
- C11 (actual local execution). Against Table 3a, our preemptions per run were 48% to 59% of the paper's and value 175% to 210%, at 5 of 5 rates, so absolute counts are not compared with the paper. Evidence: BASELINE_FIDELITY.md, results/baseline-dev/summary.json.
- C12 (actual local execution). Nodes, cost per hour and the mean interval between preemptions matched Table 3a within 5% at 5 of 5 rates. Evidence: BASELINE_FIDELITY.md, results/baseline-dev/summary.json.
- C13 (proposed). Groups were random, not zone-aligned, so the paper's cross-zone stage placement was not tested. Evidence: PROTOCOL.md, GAP.md.
- C14 (unrun). Not run: the full 1,000-seed baseline at the 5 Table 3a rates, zone-aligned bulk preemption and spot-trace replay. Evidence: PROTOCOL.md.
