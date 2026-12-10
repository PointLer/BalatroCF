# Balatro-CF Stage A.5 — 最终报告

## Material passport

- Run: `run_20261129_stage_a5_action_space_v1`
- Status: `PARTIAL_BLOCKED_LIVE_ENGINE`
- User prompt SHA-256: `37860A62A6837C2381DD9C3078F05AD5294D0C638DEAB4DFB667EACCD62652A0`
- Data: run82/run83’s existing 13 checkpoints and exact historical traces; no old file overwritten.
- Code tests: `pytest -q benchmark/tests` → 65 passed. New recorder integration test is fixture-only.
- New real games / new seeds / live RPCs / model requests: 0 / 0 / 0 / 0.

## What changed

Implemented a separately versioned, opt-in `balatro-action-space-v2-stage-a5` action provider and action-status assessor; seedless Agent observation; index/identity-preserving mapping audit; decision-driven trace/checkpoint recorder; and optional full-game hooks. The default historic runner and G2 policy remain unchanged. Full source/change hashes and exact command are in `RUN_MANIFEST.md` and project `CHANGELOG.md`.

## Findings

1. **Action space:** old Ante 1 observations had 2 categories/3 concrete actions; new static surface has 4/6. Old Ante 3 observations had 1/1; new surface has 4/5. The added statically selectable choices are pack purchases, affordable voucher purchases, and reroll. Sell/use remain CANDIDATE. `pack(...)` after a booster opens is rejected because the pinned discovery does not advertise that method.
2. **Historic execution:** 8 card buys and 5 `next_round` actions match the recorded exact parent state and have successful successor hashes. These are archived evidence, not new Stage A.5 tests.
3. **Checkpoint/observation audit:** all 13 checkpoint hashes, raw state hashes, source-observation reconstructions, restore records, and card-position mappings pass. Archived observations included seed in 13/13 cases; separately regenerated Stage A.5 views omit seed/full-deck/runtime IDs in 13/13 and preserve visible order/identity.
4. **Probe status:** all 13 have distinct semantic hashes and remain restorable, uncertified action-set candidates; 0 are fully qualified Stage A.5 probes because no alternate new action was executed in the corresponding state during this run. Ante 3’s static decision status is repaired, but its new choices remain unconfirmed by the engine.
5. **Capture:** optional code hooks support full visible observations and short successor traces. Fixture test covers two steps. The historical run has no complete play/discard observations; no new real play/discard capture occurred.
6. **Rule smoke:** 39/39 offline policy choices were in the static validated set. No choice was executed or scored for quality.

## Gates

| Gate | Status | Reason |
|---|---|---|
| A.5-1 Action space | **BLOCKED** | Static implementation and regression pass, but no new core action has live engine verification; runtime lacked Lovely/Mods/RPC. |
| A.5-2 Decision-driven capture | **PARTIAL** | Recorder and hooks work in fixture test; current live capture absent and historic non-shop observations unavailable. |
| A.5-3 Reproducibility | **PARTIAL** | 65 code tests and archived 13/13 restore records pass; no new Stage A.5 live load/replay. |
| A.5-4 Probe qualification | **BLOCKED** | 13 restorable candidates, 0 fully qualified because alternate action parameters/routes are not engine-executed. |

## Next step

Do not start Stage A.6 or seed expansion yet. Restore the previously working Lovely/Steamodded/BalatroBot runtime safely, then use isolated copies of existing Ante 1 and Ante 3 checkpoints to validate one ordinary buy, one pack purchase, one reroll, and—only after confirming an eligible target—one Joker sale/rebuy branch. Confirm a genuine play/discard observation through the recorder and replay a short trace. Preserve each branch and stop within the Stage A.5 RPC/time caps. No claim about decision quality or predictive validity follows from this engineering audit.

