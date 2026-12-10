# Decision-State Audit

## Material Passport

- ID: `run_20261124_decision_state_audit_offline`
- Status: `ANALYZED` — offline audit plus rule-only smoke; no new game/API run.
- Inputs: run82 and run83 raw game results, candidate manifests, saved observations/checkpoints, archived RPC discovery, and current runner/collector/agent code. Checksums are in `RUN_MANIFEST.md`.
- Changes: no source-code or historical raw-data changes. This audit corrects an interpretation in the earlier Stage A summary; see `stage_a_decision_audit_addendum.md`.

## Executive finding

The five Ante 3 records do **not** show that Ante 3 lacks decision value. They show a narrower problem: snapshots were captured only at the first `SHOP` state for each target Ante, while the runner's shop action enumerator omitted several RPC-supported action families. In the saved Ante 3 shops, all five Joker areas were full; the enumerator consequently exposed only `next_round`. Meanwhile, the five full-game traces contain 81 Ante 3 `SELECTING_HAND` decision rows (34 plays and 47 discards), plus shop, blind-selection, and round-evaluation rows. Those non-shop observations were not saved, so they cannot now be reconstructed as complete probes.

The eight Ante 1 observations are distinct and restorable. Under the current enumerator each exposes two action categories and three concrete actions (`next_round`, `buy(card=0)`, `buy(card=1)`). The three existing policies made 24/24 schema-legal local choices; the output shows some policy disagreement but **does not establish decision quality** because there are no reference values for these states. A complete rule-wide action set may be larger: saved observations show two affordable packs and an affordable reroll, and archived RPC schemas expose those operations, but they were not checked against the live engine in this offline audit.

For the seven G2 full games, all ended as natural losses with no recorded runner/RPC errors. They reached maximum Antes `[3,4,3,3,2,4,2]`, never Ante 5. The trace/capture policy and the limited action surface both constrain what can be learned; the current data cannot isolate seed difficulty from policy weakness.

## Existing Ante 1 state audit

The saved agent observation has these 18 top-level fields: `seed`, `ante_num`, `won`, `deck`, `shop`, `round`, `consumables`, `vouchers`, `stake`, `hand`, `packs`, `jokers`, `used_vouchers`, `hands`, `money`, `state`, `round_num`, `blinds`. This is the actual view saved for the agent: full deck contents are hidden by design and volatile card `id` fields are removed; card identity fields and list order remain. The individual observation JSON files are referenced below and are the authoritative complete payloads.

| # | Collector / seed | Money | Shop cards (index → key, cost) | Current legal actions | Offline smoke: random / greedy / G2 | Historical post-restore action |
|---:|---|---:|---|---|---|---|
| 1 | G2 / `SFQC9MERQW8` | 9 | 0→`c_sun` $3; 1→`j_mail` $4 | `next_round {}`, `buy {card:0}`, `buy {card:1}` | buy 1 / buy 0 / buy 0 | buy 0; successor recorded |
| 2 | G1 / `SFQFDCNEGB2` | 9 | 0→`j_merry_andy` $7; 1→`j_reserved_parking` $6 | same three | next / buy 1 / buy 1 | buy 1; successor recorded |
| 3 | G2 / `SFQFDCNEGB2` | 9 | same as #2 | same three | next / buy 1 / buy 1 | buy 1; successor recorded |
| 4 | G2 / `SFQLGKB3S54` | 9 | 0→`j_drunkard` $4; 1→`j_troubadour` $6 | same three | buy 0 / buy 0 / buy 0 | buy 0; successor recorded |
| 5 | G2 / `SFQMCPLEJRW` | 9 | 0→`j_photograph` $5; 1→`j_square` $4 | same three | buy 1 / buy 1 / buy 1 | buy 1; successor recorded |
| 6 | G2 / `SFQV9UDQJAN` | 9 | 0→`c_pluto` $3; 1→`c_lovers` $3 | same three | buy 0 / buy 0 / buy 0 | buy 0; successor recorded |
| 7 | G2 / `SFQUJBM6KCS` | 8 | 0→`c_mercury` $3; 1→`j_hanging_chad` $6 | same three | buy 0 / buy 0 / buy 0 | buy 0; successor recorded |
| 8 | G2 / `SFQKS4D2VZJ` | 9 | 0→`j_devious` $4; 1→`c_justice` $3 | same three | buy 0 / buy 1 / buy 1 | buy 1; successor recorded |

Across the table, the *enumerated* action taxonomy is 2 categories, but there are 3 instantiated actions (one `next_round` and two differently parameterized `buy(card=i)` calls). All 8 observations have three distinct enumerated action specs. There are 8 unique observation hashes and no exact duplicate observation; the shop-inventory signature occurs 7 times because #2 and #3 share the same seed and shop. Those two observations are not exact duplicates: their played-hand history differs (G1: Full House/Pair; G2: Flush/Full House).

The archived RPC discovery schema also advertises `buy(pack=i)`, `buy(voucher=i)`, and `reroll`. In all eight saved observations, both listed packs cost $4 or $6 while money is $8 or $9; the reroll cost is $5. Thus the snapshot contains at least three additional **candidate** action instances (`buy(pack=0)`, `buy(pack=1)`, `reroll`) that the runner does not enumerate. They are not counted as verified legal actions here because this audit did not invoke the engine for them. Vouchers cost $10 in these eight states and are not affordable from the recorded cash. This distinction matters: 3 is the current runner's action count, not a verified exhaustive engine action count.

### Mapping and restore evidence

- The 13 existing snapshot restore audits pass; for the eight Ante 1 snapshots, restored raw/visible hashes and enumerated legal actions match the saved checkpoint.
- For each Ante 1 manifest, `len(trajectory_prefix)` points to the immediately following full-game trace row. All eight rows have `state_hash == parent_state_hash`, the selected action is present in that row's legal-action list, a successor hash is recorded, and neither decision nor RPC error is recorded.
- All eight actual historical actions are `buy(card=i)`. The archived `buy` schema defines `card` as a zero-based shop-card index; the observation strips runtime IDs but preserves card-list order. Therefore the **implemented** index mapping worked in these eight actual post-load decisions. This does not verify omitted action families or every possible card target.

## Ante 3 and capture coverage

There are five valid Ante 3 snapshots, all from G2, one per seed. Every manifest records phase `SHOP` and restoration status `PASS`. In the five saved shops, Joker occupancy is 5/5. Four have consumables 2/2 and one has 1/2; however, the latter shop contains two Jokers, which cannot be bought while the Joker slots are full. The current enumerator therefore returns exactly one action, `next_round`, in all five states.

Across the five corresponding full-game traces, Ante 3 contains:

| Phase | Trace decisions | Recorded chosen actions | Runner-enumerated legal-action count |
|---|---:|---|---:|
| `SELECTING_HAND` | 81 | 34 `play`, 47 `discard` | min 119, median 436, max 1,274 |
| `SHOP` | 13 | 13 `next_round` | 1 each |
| `BLIND_SELECT` | 13 | 13 `select` | 1 each in these traces |
| `ROUND_EVAL` | 13 | 13 `cash_out` | 1 each |

The collector's `_capture` guard saves only the first `SHOP` state for an eligible target Ante and then marks that Ante seen. It does not save complete `SELECTING_HAND`, `BLIND_SELECT`, or `ROUND_EVAL` observations, nor later shops in the same Ante. Trace rows retain phase, chosen action, legal-action list, hashes, and timings, but not the full hand/state observation. Consequently the 81 Ante 3 play/discard decisions are evidence that meaningful action opportunities occurred, not recoverable full probe cases.

## RPC/action-surface audit

The archived run82/run83 discovery documents advertise `buy(card|voucher|pack)`, `sell(joker|consumable)`, `reroll`, and `use`, among other phase actions. The current `legal_actions_for_state()` shop branch in `benchmark/src/balatro_cf/full_game.py` returns `next_round` and affordable `buy(card=i)` choices only. It does not enumerate `sell`, `reroll`, `use`, or `buy(voucher=i)` / `buy(pack=i)`. The shop policy in `agents.py` chooses the cheapest affordable enumerated buy, otherwise `next_round`; the full-game G2 agent uses that shop policy.

For Ante 3, the omitted sell operation is especially consequential because all five Joker slots are occupied. The archived API schema says selling a Joker is an available operation, and the saved state has five Joker records. But the saved card records do not expose an explicit `eternal` boolean, and no live per-state sell action was attempted. Therefore this audit concludes **the runner's legal-action surface is incomplete and likely removes replacement decisions**, not that every Joker in every state is certainly sellable.

## Stage A interpretation and next step

**Do not add seeds yet.** First correct the acquisition/decision interface:

1. Enumerate and validate all engine-supported shop actions, including parameterized purchases, reroll, use, and sell where state rules permit. Test action-index mapping and engine acceptance on existing checkpoints before resuming any batch.
2. Make the collector save full observations at the decision phases the study intends to measure (shop and, if in scope, blind selection and play/discard), rather than relying on action-only traces.
3. Keep the existing G2 hand heuristic fixed while verifying the repaired action surface; then add a separate shop strategy that can compare/rebalance Jokers, purchase packs, and reroll. Do not quietly change the old policy label.
4. Only after these changes, run a small, separately versioned engineering check. Consider additional G2 seeds only if later-Ante coverage remains absent under the repaired interface; current 0/7 Ante 5+ cannot distinguish policy limitation, omitted actions, and seed difficulty.

Current conclusion: **collection logic and action enumeration need repair before deciding that more random seeds are the remedy.** The observed full-game G2 traces are natural losses without execution errors, so strategy quality remains a real candidate bottleneck, but the current action abstraction is not rich enough to isolate it.
