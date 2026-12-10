# Ante 3 Capture Diagnosis

## Material Passport

- ID: `run_20261124_decision_state_audit_offline / A3`
- Status: `ANALYZED`; only existing run82/run83 evidence used.
- Source: five G2 Ante 3 manifests and the five corresponding G2 traces; hashes in `RUN_MANIFEST.md`.
- No new game, checkpoint load, RPC, or model request.

## Why all five saved Ante 3 checkpoints say `next_round`

This is an artifact of the **saved phase plus the runner's action enumeration**, not evidence that Ante 3 has no useful decision point.

1. `SnapshottingAgent._capture()` returns unless the current phase is `SHOP`, Ante is a configured target, and that Ante has not already been saved. Once it saves one shop state, it marks the Ante seen. It therefore keeps one shop observation per eligible Ante/game, not all decisions in that Ante.
2. All five Ante 3 snapshots are at `SHOP`. Each has 5/5 Joker slots occupied. Four states also have 2/2 consumables; the fifth has 1/2 but its two shop offers are both Jokers. The runner refuses Joker buys with full slots and, in its current shop branch, emits no sell/reroll/use/pack/voucher actions. Its one remaining action is `next_round`.
3. The current shop action list agrees with the *same local generator* after save/load; that consistency is not a proof that the generator is exhaustive against the engine.

| Seed | Cash | Jokers | Consumables | Shop offers | Saved action list |
|---|---:|---:|---:|---|---|
| `SFQC9MERQW8` | 29 | 5/5 | 2/2 | `c_neptune` $3, `j_splash` $3 | `next_round` |
| `SFQFDCNEGB2` | 19 | 5/5 | 2/2 | `c_venus` $3, `j_satellite` $6 | `next_round` |
| `SFQLGKB3S54` | 19 | 5/5 | 2/2 | `j_swashbuckler` $4, `c_empress` $3 | `next_round` |
| `SFQMCPLEJRW` | 12 | 5/5 | 1/2 | `j_lusty_joker` $5, `j_dusk` $5 | `next_round` |
| `SFQUJBM6KCS` | 30 | 5/5 | 2/2 | `c_uranus` $3, `j_clever` $4 | `next_round` |

The last row also illustrates the abstraction issue: one open consumable slot does not help when the offered cards are Jokers, but an engine-supported sale/replacement decision may matter. This is a hypothesis from state and API schema, not a live-confirmed action for that specific Joker.

## Decision moments present but not captured as full observations

The five source traces contain 120 Ante 3 action rows:

- 81 `SELECTING_HAND` rows: 34 play decisions and 47 discard decisions. The runner enumerates 119–1,274 action candidates per row (median 436); this may be combinatorially large, and it is not independently proven to equal the engine's exhaustive legal set.
- 13 `SHOP` rows: all choose `next_round` under the current restricted list.
- 13 `BLIND_SELECT` rows: all choose `select`.
- 13 `ROUND_EVAL` rows: all choose `cash_out`.

Only five full observations were saved: one first eligible Ante 3 shop per G2 game. The trace rows do not contain full card/hand observations, so the play/discard states cannot be reconstructed reliably from the logs alone. Thus “not saved as a probe” is supported; “no decision opportunity occurred” is contradicted by the trace.

## What the archived API schema establishes—and does not

The stored `rpc.discover` payload advertises:

- `sell(joker=i)` or `sell(consumable=i)`;
- `buy(card=i)`, `buy(voucher=i)`, or `buy(pack=i)`;
- `reroll` and `use(consumable=i, cards=...)`.

The runner's shop branch implements only `next_round` and affordable `buy(card=i)`. The specific saved Joker records lack explicit `eternal` values, and this offline audit did not load them into the live engine. So it is valid to say the current action abstraction omitted plausible strategic options; it is **not** valid to say every omitted action would be accepted in every saved state.

## Diagnosis

- **Capture timing:** yes, it excluded complete observations from play/discard and other phases, by design of the `SHOP`-only capture guard. It also saved only one shop per Ante.
- **Action generation:** yes, the single-action Ante 3 result is directly caused by the restricted shop generator plus full Joker slots; that result is not a property of Balatro's full decision space.
- **Strategy:** likely also relevant to later-Ante coverage. G2 uses a public-hand heuristic outside shops and cheapest-affordable-buy/advance inside shops; it cannot choose omitted rebalance actions through the current interface.
- **Seeds:** not the first thing to change. The sample is only seven G2 games, but the state/action interface should be repaired before spending more on seed coverage.

Next: patch the collector/action enumerator in a separately versioned change, then validate the added action families against existing checkpoints before any new batch. No Ante 3 scientific value or probe quality has been estimated here.
