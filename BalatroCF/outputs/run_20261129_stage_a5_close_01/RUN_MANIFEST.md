# RUN_MANIFEST — run_20261129_stage_a5_close_01

- Stage: `Stage A.5-Close`; run completed; Stage A.6 is proposed but not started.
- Working directory: `D:\D_Desktop\CDC23重投\BalatroCF`.
- Runtime: Balatro 11.5 r1 / Steam build 17459173; Lovely 0.10.0; Steamodded 26.829.0; DebugPlus 1.5.3; BalatroBot 1.5.1. Current installed hashes were rechecked and match the inherited environment manifest. See `config/environment_manifest_inherited.json` and `config/source_fingerprint.json`.
- Verbatim user execution prompt: `EXECUTION_PROMPT_VERBATIM.md`, SHA-256 `0EF52DC6C43660D04C2C5CDF2A872AFA72EF562CD18C7C26876323F9119904F9`; concise scope index: `EXECUTION_PROMPT.md`, SHA-256 `B4EFAA410774E6EDB960AB5E3F2623F11AFA14F6F521252F5071C4466DAFC010`.
- Starting `CODEX_NEXT_RUN.md` snapshot: `config/CODEX_NEXT_RUN_at_start.md`, SHA-256 `675040AC0F09FF75AB5FB99AC59463CD7143A61A22D5413B16B2A8C260B83ADE`.
- Run config: `config/run_config.json`; source and executable fingerprints: `config/source_fingerprint.json`.
- Source A1 checkpoint copy SHA-256: `464DE6DBB86A640639DC1A01D1897670B2B8F52922E828B8E43399AFA1BC286F`; A3 checkpoint copy SHA-256: `14B6E622B062D137DA8A69681301FF2C4E289B9BFDEBD8F64C3F3C0076E46BD9`.
- Generated SELECTING_HAND checkpoint: `data/checkpoints/selecting_hand_SFQUJBM6KCS.jkr`, SHA-256 `346F337FF71C81B4AD62F68764FC9CF3EC0301BB1A0D13A2022BBDA565E1BF61`.
- Live scope: no new seed or full game; no LLM/API. Real play/discard from one hand root, play replay, and one exact non-Eternal Joker sale followed by purchase of `j_splash`.
- Result: 1 new hand `QUALIFIED` probe; cumulative manifest has 3 `QUALIFIED`, 12 `PARTIAL`. See `qualified_probe_manifest.csv`.
- Hand checkpoint caveat: pre-save raw state hash `bbd71d47…`; post-load raw state hash `836fe96a…`. Only empty inactive `shop/packs/vouchers` areas were omitted on load; phase-active projection and legal action list matched. Repeated loaded-root hash was stable 3/3; play successor replay matched 1/1. This distinction is retained in the protocol and report.
- Cost from first health: 78 RPC calls, 0 RPC errors, 27 state-changing attempts, 13 environment-action attempts, 341.767 seconds wall-clock (including two safe local phase-assertion corrections); cumulative RPC blocking time 103.141366 seconds. Full log: `logs/rpc_cost_log.jsonl`; profile: `stage_a5_live_cost_profile.csv`.
- Tests: both run-scoped scripts pass `python -m py_compile`; finalizer checked sequential RPC log IDs, branch outcomes, action/manifest provenance, and matching cost totals. Existing full benchmark suite 67/67 passed in A.5-Live and was not rerun because no project runtime code changed.
- No project runtime/controller/protocol implementation was modified. Added scripts are run-scoped only: `scripts/stage_a5_close_live.py` and `scripts/finalize_stage_a5_close.py`.
- Final deliverables: `stage_a5_close_report.md`, `play_discard_branch_validation.csv`, `evaluation_protocol_v1.md`, `qualified_probe_manifest.csv`, full RPC ledger, and `stage_a6_proposed_config.yaml`.
- Stop condition: do not start Stage A.6 until explicit user authorization.
