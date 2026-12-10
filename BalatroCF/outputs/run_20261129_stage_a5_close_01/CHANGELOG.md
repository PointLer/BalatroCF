# Stage A.5-Close Run Changelog

## 2026-11-29

- Created isolated run `run_20261129_stage_a5_close_01`; copied existing A1/A3 checkpoints into this run and verified source SHA-256 values. No historical checkpoint, Main frozen set, supplemental set, or previous run output was modified.
- Added `scripts/stage_a5_close_live.py` as a run-scoped live RPC executor with first-health accounting, full request/result logging, 20-minute and 30 state-change guards, MENU precheck, `play_ready` gate, checkpoint recovery, branch capture, and cleanup.
- Two early execution attempts stopped at local phase assertions before the intended hand action; those runs made no play/discard RPC and their health, load, purchase, cleanup, and costs remain in `logs/rpc_cost_log.jsonl` and attempt reports. The phase expectation was corrected and cumulative budgets preserved.
- Checkpoint save/load audit found empty inactive SHOP/PACK/VOUCHER fields are omitted by gamestate after hand-state restoration. The raw hash difference was not erased; only the phase-active projection was used to establish hand decision equivalence, alongside exact legal-action and repeated-root checks.
- Executed and recorded the three hand action calls, then an exact-state non-Eternal Joker sale and resulting purchase branch. No new seed, full game, model inference, or external API was used.
- Added `scripts/finalize_stage_a5_close.py`; it emitted the play/discard CSV, updated run-local qualified manifest, method cost profile, and cost summary after checking raw log sequence and totals.
- Added `evaluation_protocol_v1.md`, `stage_a5_close_report.md`, and `stage_a6_proposed_config.yaml`; updated root project progress, CHANGELOG, and `CODEX_NEXT_RUN.md` to leave A.6 pending explicit authorization.
- Project runtime/agent code unchanged. Existing 67-test suite inherited from A.5-Live; not rerun. Both run scripts passed Python syntax compilation and output integrity checks.
