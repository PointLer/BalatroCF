# G2 Late-Ante Failure Analysis

## Material Passport

- ID: `run_20261124_decision_state_audit_offline / G2-late-ante`
- Status: `ANALYZED`; seven existing G2 full-game traces only.
- No new game, retry, seed, LLM, or RPC call.

## Seven existing G2 runs

| Seed | Outcome / terminal reason | Max Ante recorded | Environment actions | Defeated-blind events | Last trace state (Ante, round, action) | Wall time | Recorded action-RPC latency |
|---|---|---:|---:|---:|---|---:|---:|
| `SFQC9MERQW8` | natural loss / `game_over` | 3 | 72 | 7 | `SELECTING_HAND` (3, 8), play | 635.8 s | 606.7 s |
| `SFQFDCNEGB2` | natural loss / `game_over` | 4 | 85 | 9 | `SELECTING_HAND` (4, 10), play | 725.9 s | 696.6 s |
| `SFQLGKB3S54` | natural loss / `game_over` | 3 | 78 | 8 | `SELECTING_HAND` (3, 9), play | 617.2 s | 588.1 s |
| `SFQMCPLEJRW` | natural loss / `game_over` | 3 | 62 | 7 | `SELECTING_HAND` (3, 8), play | 533.6 s | 504.6 s |
| `SFQV9UDQJAN` | natural loss / `game_over` | 2 | 38 | 4 | `SELECTING_HAND` (2, 5), play | 320.6 s | 295.9 s |
| `SFQUJBM6KCS` | natural loss / `game_over` | 4 | 92 | 9 | `SELECTING_HAND` (4, 10), play | 756.6 s | 727.1 s |
| `SFQKS4D2VZJ` | natural loss / `game_over` | 2 | 48 | 5 | `SELECTING_HAND` (2, 6), play | 400.9 s | 375.7 s |

Summary: 7/7 natural losses, no recorded decision/RPC errors, 475 environment actions, 49 defeated-blind events, 3,990.7 s total wall time (about 66.5 min; mean 570.1 s/game). Summed per-action RPC latency is 3,794.7 s, about 95.1% of these G2 wall times. This is the strongest measured cost component; the residual includes startup, readiness, snapshot work, and other unmeasured time, so it should not be labeled entirely as animation or waiting.

The trace records end on a `play` decision in `SELECTING_HAND`; its successor hash equals the result's `final_state_hash`, and the game result is natural `GAME_OVER` loss. The terminal snapshot does not preserve the losing blind identity, blind target, accumulated score, or remaining hands/discards. Those fields are `unknown` from these artifacts; the Ante/round and last action are not enough to infer them.

## Is the missing Ante 5 state a capture-timing issue or a strategy issue?

Both questions need separate answers:

- **Capture timing cannot explain failure to produce an Ante 5 shop.** The configured capture targets are Ante 1/3/5/7 and the capture hook is called before every agent action; an Ante 5 shop would have been captured if reached. No G2 game reached Ante 5: max-Ante distribution is 2:2 games, 3:3 games, 4:2 games. The sample is only seven, so 0/7 is descriptive rather than proof that the event is impossible.
- **Capture timing does lose other decision states.** In Ante 3 the collector stores only the first shop observation; it does not save play/discard or blind-selection observations. This affects state diversity, not the fact that no Ante 5 target occurred.
- **The strategy/action interface is a plausible coverage bottleneck.** G2's non-shop controller is the fixed `PublicHandHeuristic`; its shop policy is cheapest affordable enumerated purchase, else `next_round`. The legal-action generator omits RPC-advertised shop actions such as selling, rerolling, using consumables, and buying packs/vouchers. With all five Joker slots full in every Ante 3 saved shop, this omission prevents the policy from expressing a replacement decision through the current interface. The data do not isolate how much of the later-Ante failure is due to this, the heuristic itself, or seed difficulty.

## Recommendation

Do not run another five-seed G2 batch yet. First repair and test the action/capture path against existing checkpoints: (a) comprehensive state-conditional legal-action enumeration and mapping; (b) full-observation capture for every target decision phase; (c) a separately versioned stronger shop policy only after the action surface is correct. Then use a small engineering validation and decide whether extra random seeds are needed. This avoids spending most of the time on repeated RPC-heavy games through an action interface that currently hides meaningful choices.
