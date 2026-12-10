# RUN MANIFEST

- run_id: `run_20260927_212606_d5`
- working_directory: `D:\D_Desktop\CDC23重投\llm_agent_eval_study`
- execution_time_local: `2026-09-27 21:26` 起，分析完成于本 run 创建后
- current instruction actually read: `CODEX_NEXT_RUN.md` (D4 v1.0)
- candidate D5 file actually read: `D5.md` (byte-identical duplicate of CODEX_NEXT_RUN.md)
- live RPC/model requests: `0`
- old Main/supplemental/reference/raw data: read-only

## Commands

```text
Get-FileHash CODEX_NEXT_RUN.md,D5.md,Balatro_CF_CODEX_NEXT_RUN_D4_v1.md,EXPERIMENT_PLAN.md -Algorithm SHA256
python outputs/run_20260927_212606_d5/diagnosis/analyze_d4.py
python -m py_compile outputs/run_20260927_212606_d5/diagnosis/analyze_d4.py
```

## Source inputs

See `SOURCE_PLAN_HASHES.json`. D4 input artifacts used read-only:

- `outputs/run_20260926_202100_d4/D4_RELATIONAL_AUDIT_12.csv`
- `outputs/run_20260926_202100_d4/D4_REFERENCE12_VALUES.jsonl`
- `outputs/run_20260926_202100_d4/reference_v2_outcomes.jsonl`
- D4 `reference_traces/`
- D2 provenance traces under `outputs/c_pilot_01/run_20260922_224757_d2/reference_traces/`
- `benchmark/src/balatro_cf/rollout.py`
- `outputs/run_20260926_202100_d4/d4.py`

## New files

- `D5_PLAN_CONFLICT.md`
- `D5_MECHANISM_DIAGNOSIS.md`
- `D5_REPORT.md`
- `diagnosis/D5_ACTION_VALUE_AUDIT.csv`
- `diagnosis/D5_DIAGNOSIS_SUMMARY.json`
- `diagnosis/analyze_d4.py`

No existing benchmark, reference, checkpoint, or historical output was overwritten.
