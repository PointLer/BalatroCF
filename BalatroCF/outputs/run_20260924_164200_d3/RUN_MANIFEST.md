# C-Pilot-01 v2-D3 run manifest

- run_id: `run_20260924_164200_d3`
- working directory: `D:\D_Desktop\CDC23重投\llm_agent_eval_study`
- execution prompt snapshot: `EXECUTION_PROMPT.md`
- execution prompt SHA-256: `BEC42AD98FF426D02E4AC2D22331B5E7801DFD52BE9F54EBA55ACA2E9681FCC3`
- current root prompt: `CODEX_NEXT_RUN.md` now contains the same D3 snapshot; the former D2 prompt was moved to `notes/archive/prompts/CODEX_NEXT_RUN_before_D3_20260924.md`
- run mode: read-only evidence audit and derived reanalysis; no live game or model calls
- historical runs reused: `outputs/c_pilot_01/run_20260922_224757_d2` and `outputs/c_pilot_01/run_20260924_081500_d2_deepseek`
- fixed seed set: `D2G269A1`, `D2G269A2`, `D2G269A3`; permanently development-exposed, registry remains `OVERLAP_UNCHECKED`
- shared non-shop controller: `public_hand_heuristic_v2.0`, SHA-256 `b2ffd71e0179f5f866ed03881dbf752f0bd9f9bc0b19adaf365b55dc9ce42f7d`
- deck/stake confirmed from live start records: `RED` / `WHITE`
- new Qwen requests: 0
- new DeepSeek requests: 0
- formal C-PRED/C-INC: `NOT_TESTED`
- source protection: 238 files hashed; 0 changes detected
- environment protection: 38 D2 environment entries matched

## Command

```powershell
python outputs/run_20260924_164200_d3/audit_d3.py
```

The script only reads preserved D2 traces, start/terminal snapshots, RPC logs, reference values and protected source/state files. It writes derived CSV/JSON/Markdown into this run directory and does not call RPC or an LLM endpoint.

## Historical command evidence limitation

The D2 manifest records the entrypoint and `--local --games` intent, but the saved D2 script accepted positional `local`/`games` arguments. The exact historical shell argv cannot be certified from the manifest alone; this discrepancy is preserved rather than silently normalized.
