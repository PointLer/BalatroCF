# Ante 1 Probe Smoke Report

## Material Passport

- ID: `run_20261124_decision_state_audit_offline / A1-smoke`
- Status: `ANALYZED`; eight existing observations, three existing rule policies, one decision per policy/state.
- Execution: local Python only; 24 choices total, no game/RPC/LLM/reference call.
- Random baseline: existing `DeterministicRandomLegal`, seed `20261117`; deterministic key derived from `case_id=offline:{seed}:step{trajectory_prefix_length}`.

## Observation and action surface

The saved agent observation contains 18 top-level fields: `seed`, `ante_num`, `won`, `deck`, `shop`, `round`, `consumables`, `vouchers`, `stake`, `hand`, `packs`, `jokers`, `used_vouchers`, `hands`, `money`, `state`, `round_num`, `blinds`. It omits full deck contents and volatile runtime card IDs by the shared observation rule; it preserves card identities and list ordering used for indexed actions.

All eight saved observations are Ante 1 `SHOP` states, with $8–$9, zero owned Jokers, empty consumable slots, and two affordable `shop.cards`. The current runner enumerates **2 action categories** (`next_round`, `buy`) and **3 distinct concrete actions** (`next_round {}`, `buy {card:0}`, `buy {card:1}`). The parameterized buy actions target different cards and are not duplicates.

The saved state also has two booster packs priced $4 or $6 and reroll cost $5 in every case; archived RPC discovery advertises `buy(pack=i)` and `reroll`, but the current generator does not include them. These are plausible extra choices, not engine-validated legal actions in this offline run. Vouchers cost $10, above recorded cash. There are no owned Jokers or consumables to sell/use.

## Per-state smoke

`R` = deterministic random legal; `E` = greedy economy; `H` = public-hand greedy (in a shop this delegates to the same greedy-economy rule).

| State | Current three actions | R | E | H | Historical action after checkpoint restore |
|---|---|---|---|---|---|
| run82 / `SFQC9MERQW8` | next; buy0=`c_sun`; buy1=`j_mail` | buy1 | buy0 | buy0 | buy0 |
| run82 / `SFQFDCNEGB2` G1 | next; buy0=`j_merry_andy`; buy1=`j_reserved_parking` | next | buy1 | buy1 | buy1 |
| run82 / `SFQFDCNEGB2` G2 | same offers | next | buy1 | buy1 | buy1 |
| run82 / `SFQLGKB3S54` | next; buy0=`j_drunkard`; buy1=`j_troubadour` | buy0 | buy0 | buy0 | buy0 |
| run82 / `SFQMCPLEJRW` | next; buy0=`j_photograph`; buy1=`j_square` | buy1 | buy1 | buy1 | buy1 |
| run82 / `SFQV9UDQJAN` | next; buy0=`c_pluto`; buy1=`c_lovers` | buy0 | buy0 | buy0 | buy0 |
| run83 / `SFQUJBM6KCS` | next; buy0=`c_mercury`; buy1=`j_hanging_chad` | buy0 | buy0 | buy0 | buy0 |
| run83 / `SFQKS4D2VZJ` | next; buy0=`j_devious`; buy1=`c_justice` | buy0 | buy1 | buy1 | buy1 |

## Smoke results and limits

- 24/24 outputs selected one action from the supplied legal-action list; no parse or policy errors.
- R outputs: 4×`buy(card=0)`, 2×`buy(card=1)`, 2×`next_round`.
- E and H each output 4×`buy(card=0)` and 4×`buy(card=1)`; their shop behavior is the same rule, so they are not independent policy families here.
- Across the three outputs, four state rows show two distinct choices and four rows are unanimous. This establishes limited behavior variation, not which action is better.
- Eight observation hashes are unique; no exact duplicate. There are seven shop-inventory signatures because the same seed appears under G1 and G2; that pair differs in played-hand history and observation hash.
- The historical actions are separate evidence: for every snapshot, the following trace row matches the parent-state hash, records an action contained in its saved legal list, and has a successor hash without RPC/decision error. All 13 snapshot restore audits across both runs pass, including these eight.

No reference Q/action values are attached to these Stage A observations. Therefore no local-quality, regret, decision accuracy, or rank statistic was computed. The smoke uses only the currently enumerated three actions, so it cannot test robustness to omitted packs, reroll, sell, or use choices. The outcome must not be described as LLM behavior or as probe validation.
