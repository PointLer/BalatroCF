# Stage A.5 run changelog

- Added `balatro-action-space-v2-stage-a5`, an opt-in status-aware action provider; it distinguishes `CANDIDATE`, `RULE_VALIDATED`, `ENGINE_VERIFIED`, and `REJECTED`, while leaving the frozen legacy action provider unchanged.
- Added an agent-visible observation sanitizer that removes seed/RNG/full-deck/runtime-card-ID fields without changing card ordering or action indices.
- Added decision-driven recording with separate Agent-visible and full engine state files, semantic hashes, action status, parent/seed/policy provenance, optional stratified checkpoints, and bounded optional full-game hooks.
- Added ten tests for action schema/status, indexing, full-slot/resource boundaries, hidden-information removal, checkpoint sampling, persisted observation/engine views, and a multi-step fixture-only full-game capture with terminal marking.
- Fix found during integration test: an inner import shadowed the module-level action assessor and raised `NameError`; removed the shadowing import. Final full suite: 65 passed.
- No frozen protocol, historical run, G2 policy, game state, or model configuration was changed. No real-engine RPC or game start occurred.

