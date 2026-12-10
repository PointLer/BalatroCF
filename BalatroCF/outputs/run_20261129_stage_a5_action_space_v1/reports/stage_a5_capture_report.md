# Stage A.5 — 决策驱动采集

The new `DecisionTraceRecorder` is an opt-in hook. It writes the exact Agent-visible observation before selection, the full engine state separately, then appends selected action, status, semantic hash, successor hash, timings, root/seed/policy provenance, and optional checkpoint path. Terminal states are recorded separately and never sent to a policy. `StratifiedCheckpointSampler` limits saved checkpoints by root and (Ante, phase, action-category) stratum. `run_full_game()` gained optional action-provider, observation-builder, and recorder hooks; the default frozen runner and old G2 policy remain unchanged.

The new fixture integration test wrote SHOP → BLIND_SELECT → GAME_OVER, preserving two action successor hashes and a separately classified terminal row. This proves the software pathway and short trace structure, not a real Balatro trajectory.

Re-auditing historical coverage:

- All 13 restorable snapshots are SHOP observations (8 Ante 1, 5 Ante 3).
- Ante 3 G2 raw traces show 81 hand-phase rows across five games, but those rows do not preserve full hands/observations; a genuine play/discard Agent view cannot be reconstructed from them.
- The prior collector captured only the first SHOP state in an eligible Ante. This Stage A.5 run did not launch a new collector, so it did not create a new live play/discard observation.
- Offline data now contains 13 separate, seedless Stage A.5 views derived from saved full states. Do not represent them as observations newly delivered to an Agent during gameplay.

The capture schema can represent short sequential traces and optional restorability, but new Stage A.5 real capture and checkpoint reload/replay remain untested. Before future live collection, the collector must call the recorder at every decision phase, not only the first Ante SHOP, and must explicitly supply the unmodified collection policy and seed in metadata (never in the Agent view).

