# Stage A.5 — 引擎验证

Status: **BLOCKED for new engine verification**.

Current read-only preflight found the Balatro executable at `E:\Software\Steam\steamapps\common\Balatro\Balatro.exe` (file version 11.5 r1), but the expected `Mods` folder and Lovely `version.dll` were absent. No Balatro or Steam process was present; TCP port 12346 was not listening. The permitted one-start condition was not met because BalatroBot cannot be established without Lovely. No game was launched, no checkpoint was loaded, and no RPC request was issued.

Archived historic evidence remains usable with a narrower label: 13/13 old checkpoints had restore status PASS and matched saved checkpoint hashes; each had one action whose trace row matched the parent state hash, recorded no error, and had a successor-state hash (8 `buy(card=i)`, 5 `next_round`). This verifies those historical actions under the archived runtime, not new action families or today’s installation.

| Action family | New status | Evidence / remaining check |
|---|---|---|
| Existing `buy(card=i)` | Historic exact execution for 8 selected actions; alternate offers are static only | Need live branch execution for both offered index targets on isolated checkpoints. |
| Existing `next_round` | Historic exact execution for 5 selected actions | No new live replay. |
| `buy(pack=i)` | RULE_VALIDATED only | Need restore → buy/open → verify inventory/phase/pack state. |
| `buy(voucher=i)` | RULE_VALIDATED where affordable; otherwise REJECTED | Need live purchase branch and voucher-state diff. |
| `reroll` | RULE_VALIDATED by listed cost and funds | Need live reroll branch and inventory/price change. |
| `sell(joker=i)` | CANDIDATE | Historic observations often lack explicit Eternal property; cannot assume sale is possible. Must inspect exact target and confirm sale delta. |
| `sell(consumable=i)`, `use(consumable=i, ...)` | CANDIDATE | Consumable-specific usability/target rules not covered by current visible schema. |
| `pack(...)` after booster opens | REJECTED | Method absent from pinned discovery. Do not route to another RPC without live evidence. |
| `play` / `discard` | RULE_VALIDATED in unit fixtures only | No full historical hand observation or current engine available for a real target-index replay. |

Therefore zero new Stage A.5 action categories were live-verified in this run. Do not treat the 44 old selected-action records/validation rows as new action-family validation.

