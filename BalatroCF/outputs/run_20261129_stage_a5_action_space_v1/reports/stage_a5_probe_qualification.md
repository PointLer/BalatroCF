# Stage A.5 — 局部测验候选资格

## Current decision classification

With the expanded static action surface, all 13 states have at least two semantically distinct `RULE_VALIDATED` actions and are classified `DECISION` in the rule-only audit. This is a meaningful correction to the old generator: Ante 3 no longer appears forced solely because the previous action list omitted choices.

## Qualification counts

- 13/13 historic checkpoints remain restorable according to the existing records and file/hash rechecks.
- 13/13 have an exact historical action trace with a successor hash.
- 8/8 Ante 1 cases and 5/5 Ante 3 cases are therefore **restorable, uncertified action-set candidates**.
- 0/13 are fully qualified Stage A.5 probes: no alternate new action was executed from the corresponding checkpoint in the current Stage A.5 run. The 5 Ante 3 candidates depend on new pack/voucher/reroll routes, all still awaiting live confirmation. The Ante 1 candidates likewise have unexecuted alternate pack/reroll actions.

`qualified_probe_manifest.csv` retains each state and its individual conditions. “Candidate” here means traceable and restorable with multiple static actions; it does not mean high-information, strategy-discriminating, or measurement-valid.

## Rule-policy selection smoke

Existing random, greedy-economy, and public-hand-greedy policies each selected from the static action list on all 13 states (39/39 no parse/selection errors). This was non-executing local smoke only. Greedy-economy and public-hand-greedy selected card purchases on all Ante 1 states and `next_round` on all Ante 3 states; random sometimes selected pack/reroll/voucher options. These choices do not establish action quality, engine legality of new actions, or strategy performance. No policy was scored against reference-Q.

There was no real play/discard, full-slot sell/rebuy, consumable-use, pack-opening, or 1/2/4-step live trajectory in this run. `offline_rule_selection_smoke.jsonl` marks every row `executed_in_game=false` and `is_model_quality_evidence=false`.

