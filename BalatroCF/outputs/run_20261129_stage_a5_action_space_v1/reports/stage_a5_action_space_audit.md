# Stage A.5 — 动作空间审计

## Material passport

ID: `run_20261129_stage_a5_action_space_v1 / action-surface-v2`. Data source: 13 existing run82/run83 checkpoints; no new game or state-changing RPC. Full row-level results are in `data/action_space_comparison.csv` and `data/action_validation_results.csv`.

## Three layers

| Layer | Evidence in this run | Result |
|---|---|---|
| Game/RPC advertised surface | Archived `rpc.discover` from BalatroBot 1.5.1 | Has `buy`, `sell`, `reroll`, `use`, `select`, `skip`, `play`, `discard`, `cash_out`, etc. It does not advertise a `pack` RPC method. |
| Runner enumeration | Frozen `legal_actions_for_state()` plus opt-in Stage A.5 enumerator | Legacy runner omitted pack purchases, vouchers, rerolls, selling and consumable use in SHOP. The legacy booster-open branch emits `pack(...)`, which is rejected against the pinned method list. |
| Agent-selectable / executable evidence | Rule validation plus historic exact action trace | New static actions are not live-certified. Historical exact actions were 8 card buys and 5 `next_round`s, each with a matching parent hash, no action error, and successor hash. |

## Action inventory change

| Checkpoint group | Legacy surface | Stage A.5 static surface | Additional status |
|---|---|---|---|
| 8 Ante 1 shops | 2 categories, 3 instances (`next_round`, two `buy(card=i)`) | 4 categories, 6 selectable instances (`buy.card`, `buy.pack`, `reroll`, `next_round`) | Two pack buys and reroll per state; voucher rejected as unaffordable. |
| 5 Ante 3 shops | 1 category, 1 instance (`next_round`) | 4 categories, 5 selectable instances (`buy.pack`, `buy.voucher`, `reroll`, `next_round`) | Joker shop purchases rejected with full slots; sell/use remain candidates pending state-specific checks. |

Across all 13 states: 26 pack buys, 5 voucher buys, and 13 rerolls pass implemented static rules; 25 Joker-sale, 9 consumable-sale, and 9 consumable-use instances remain `CANDIDATE`; 8 unaffordable voucher purchases are `REJECTED`. The exported file records each exact argument, price/resource reasoning, and target identity. `RULE_VALIDATED` is not a substitute for execution on the current engine.

The 5 Ante 3 states now expose plausible choices beyond `next_round` under static checks. That corrects the old abstraction’s forced-action diagnosis, but does not yet establish which sell/use/pack interactions the current installation accepts.

## Parameter and identity checks

All 13 archived checkpoints match their checkpoint file SHA-256, canonical parent-state hash, historic observation reconstruction, and historic restore audit. Stage A.5 views were regenerated from full states: all omit seed and hidden full-deck contents, remove runtime IDs, and preserve all card-area ordering/identity mappings (13/13). The historic saved observations themselves included seed on 13/13; they were not modified. New Stage A.5 observation files are separate and safe for an Agent-facing prompt. Engine-verification evidence is keyed by the canonical full engine-state hash plus action, not by the seed-hidden Agent-view hash, so public-equivalent states cannot inherit one another’s certificate.

Play/discard inputs remain structured as an action plus zero-based hand indices. The validator rejects wrong phase, empty/duplicate/out-of-range indices, over-limit selections, and exhausted resources; existing combination enumeration remains internal. However, these five Ante 3 checkpoint files are all SHOP states. The historical logs do not include complete hand observations, so the new play/discard validator has fixture-test evidence only in this run.

## Booster-opening interface

Archived discovery has `buy(pack=i)` for buying/opening a shop pack but no `pack` method for choosing/skip after opening. The legacy runner’s `pack(card=...)` and `pack(skip=...)` therefore cannot be treated as supported actions. Stage A.5 rejects them instead of inventing an alias. The correct post-open mapping needs a fresh live discovery/engine check before use.

