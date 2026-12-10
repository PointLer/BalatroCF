# Engine Intervention Capability Audit v2

## Material Passport

- Artifact: H3 supplemental runtime/API capability audit
- Date: 2026-09-15
- Runtime target: BalatroBot `v1.5.2` CLI / installed Lua manifest `1.5.1`
- Live RPC status: `UNAVAILABLE` (`127.0.0.1:12346` refused connections after a 30 s startup health timeout)
- Installed OpenRPC source: `%AppData%/Balatro/Mods/balatrobot/src/lua/utils/openrpc.json`
- Installed OpenRPC SHA-256: `FA8FE0559B3EFA1155DCFCE2152F6A6D90486AF6CE081BB92720FD7CBDC52FBE`
- Verification status: `ANALYZED / LIVE rpc.discover PENDING`

The installed specification declares `rpc.discover`, but the current endpoint did not
become healthy, so a live discovery response could not be saved. The tables below are
therefore a provisional capability inventory from the exact installed OpenRPC document
and Lua endpoint source—not a claim that each operation succeeded in this run.

## Runtime recovery result

The project runtime wrapper was launched in experiment mode with the frozen Balatro,
Lovely and BalatroBot paths. The BalatroBot manager started the game process, waited
for `127.0.0.1:12346`, and stopped after its 30-second health timeout. The per-instance
game log was empty and no new Lovely log appeared, indicating that the injected mod
server did not initialize. No residual Balatro or BalatroBot process was left running.

## `set` capability

| Requested field | Declared in installed OpenRPC | Current live execution evidence | Supplemental decision |
|---|---:|---|---|
| `money` | yes | Prior real-RPC audit changed live `money` 7→8 | engine setter validated |
| `hands` | yes | Prior disposable real-RPC audit returned `round.hands_left=1` | setter validated; downstream persistence pending |
| `discards` | yes | Prior disposable real-RPC audit returned `round.discards_left=1` | setter validated; downstream persistence pending |
| `chips` | yes | not re-executed | capability declared only |
| `ante` | yes | not re-executed | capability declared only |
| `round` | yes | not re-executed | capability declared only |
| `boss` | **no** | no setter in installed schema or `rpc.py` allow-list | unsupported in current version |
| `shop` | yes, boolean restock | not re-executed | declared; unsuitable as an isolated construct intervention |

## `add` capability and Joker properties

The installed OpenRPC and `add.lua` accept:

- required `key`;
- `edition`: `HOLO`, `FOIL`, `POLYCHROME`, or `NEGATIVE` (Jokers accept all);
- `eternal`: boolean, Joker only;
- `perishable`: positive integer round count, Joker only;
- `rental`: boolean, Joker only.

The implementation builds an `SMODS.add_card` call, attaches the corresponding
edition/sticker, and explicitly sets `perish_tally` when requested. This makes the
following branch construction technically plausible:

```text
common parent checkpoint
  ├─ add(key=X, edition=A)
  └─ add(key=X, edition=B)
```

However, it is not yet `ENGINE_VALIDATED_VIA_BRANCH_CONSTRUCTION`. Live execution must
still prove identical Joker key/position, money, shop inventory, legal actions and all
non-target state, with only the intended property plus unavoidable representation
fields differing. A schema declaration alone does not establish intervention purity.

Rental and perishable also require a natural-reachability check under White Stake.
If they require a different stake or ruleset, they must be labeled supplemental-only
and cannot be mixed with Main Pilot conditions. Edition is the preferred first live
audit because it is directly accepted by `add` and can be observed in card modifiers.

## Save/load and executable actions

The installed specification declares `save`, `load`, `gamestate`, `health`,
`rpc.discover`, `start`, `menu`, `select`, `skip`, `play`, `discard`, `cash_out`,
`next_round`, `reroll`, `buy`, `sell`, `use`, `rearrange`, `add`, and `screenshot`.
Prior Main Pilot evidence validates save/load and the gameplay actions used there, but
this run did not refresh the live discovery response.

## Family implications

| Family | Capability conclusion | Construct conclusion |
|---|---|---|
| money/economic | real engine setter already validated | eligible for new non-overlapping Stage-A mining; no supplemental Stage-B pairs yet |
| hands/discards | real setters exist and returned live values | not yet engine-validated downstream; persistence/replay gate remains |
| Joker property | `add` supports properties in installed API | potentially valid via branch construction, but live purity audit remains; not yet engine-validated |
| Joker slot pressure | no direct slot setter discovered | action-induced route remains confounded and `NOT_CONFIRMATORY_READY` |

## Stop decision

Because live `rpc.discover`, downstream resource replay and property branch construction
could not be executed, this artifact cannot promote a second family to
`ENGINE_VALIDATED` or freeze the supplemental protocol.
