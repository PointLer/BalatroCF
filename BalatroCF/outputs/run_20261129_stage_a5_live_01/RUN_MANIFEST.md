# RUN_MANIFEST — run_20261129_stage_a5_live_01

- Status: `STAGE_A5_LIVE_PARTIAL_GATES_COMPLETE`
- Working directory: `D:\D_Desktop\CDC23重投\BalatroCF`
- Execution prompt snapshot: `EXECUTION_PROMPT.md`; SHA-256 `acb90e0acde8cabba6cc6eda50222efb0f220abbdb67736058560d333cf3feab`.
- Entry `CODEX_NEXT_RUN.md` snapshot SHA-256: `0d1246455daadac908e21b4bcfdeffd43a03c5e3297ac7ff7ba0d68d2380f6e5`. The root pointer is updated after this run to Stage A.6 pending user authorization.
- Experiment plan: `EXPERIMENT_PLAN.md`; SHA-256 `7b7731392804563f8747091fdfa9dc8dacf0f8815832efb0d2aae2014e20e6fd`.
- Environment versions and file hashes: `config/environment_manifest.json`.
- Code fingerprints: `config/source_fingerprint.json`; no git metadata exists.
- Frozen historical inputs: run82/run83 checkpoints and manifests, plus Stage A.5 offline run; source raw files untouched. Four checkpoint copies and SHA-256 values are listed below.
- Checkpoint copy hashes: `ante1_SFQC9MERQW8.jkr` C9D729…; `ante3_SFQC9MERQW8.jkr` 14B6E6…; `ante1_SFQUJBM6KCS.jkr` 464DE6…; `ante3_SFQFDCNEGB2.jkr` 786A8E…. Full values in `config/checkpoint_copy_hashes.json`.
- Live data: 10 isolated branches plus one local validator rejection; 2 local traces of 5 environment actions each, replay 5/5 exact successor hashes; no full game, no new seeds, no LLM.
- Gate reports: `reports/stage_a5_live_runtime_report.md`, `stage_a5_live_capture_report.md`, `stage_a5_short_rollout_report.md`, `stage_a5_live_final_report.md`.
- Tests: `python -m pytest benchmark/tests/test_action_space_stage_a5.py -q` → 12 passed; `python -m pytest benchmark -q` → 67 passed.
- Live RPC accounting: 69 itemized requests, 31 state-changing RPC attempts, 20 environment-action attempts, 0 logged failures; 10 prior read-only preflight requests counted separately. Detailed call records: `logs/live_rpc_calls.jsonl`.
- Tracked live interval: 12.795 minutes between first and last itemized call. The preflight batch lacks complete per-call timestamps, so this is not a claim of exact end-to-end wall-clock.
- Terminal live state: returned to MENU and health=ok. User save untouched.
