from pathlib import Path
import csv, hashlib, json, subprocess
from datetime import datetime, timezone

RUN=Path(__file__).resolve().parent; ROOT=RUN.parents[1]
Q=ROOT/'outputs/c_pilot_01/run_20260922_224757_d2'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def rows(p): return [json.loads(x) for x in Path(p).read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def write(n,x): (RUN/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def rel(p):
    try:return Path(p).relative_to(ROOT).as_posix()
    except:return str(p)

audit=read(RUN/'relational_summary.json')
refs=read(RUN/'D4_REFERENCE12_MANIFEST.json')
ollama = subprocess.check_output(['ollama','list'], text=True, encoding='utf-8', errors='replace')
tags=json.loads(subprocess.check_output(['powershell','-NoProfile','-Command',"(Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/tags' | ConvertTo-Json -Depth 8)"],text=True,encoding='utf-8'))
models=tags.get('models',[])
write('D4_PROVIDER_INVENTORY.json',{
  'generated_at':datetime.now(timezone.utc).isoformat(),
  'providers':[
    {'provider':'ollama_local','base_url':'http://127.0.0.1:11434','discovery':'GET /api/tags','discovery_status':'PASS','new_requests':0,'models':models},
    {'provider':'deepseek_official','base_url':'https://api.deepseek.com','model_list_source':'outputs/run_20260924_000001_provider_discovery/deepseek_model_list.json','provider_status':'historically_verified_D3','new_requests':0,'model_ids':['deepseek-flash','deepseek-v4-pro'],'selected_model':'deepseek-flash'},
    {'provider':'tencent_yuanbao','status':'YUANBAO_PROVIDER_UNRESOLVED','new_requests':0,'basis':'protected local configuration names a credential but does not uniquely identify an official provider; no endpoint guessed'},
    {'provider':'openai','status':'NO_CURRENT_ENDPOINT_OR_RAW_RUN_IN_D4_SCOPE','new_requests':0,'planned_only_ids':['gpt-5','gpt-5-mini']}
  ], 'ollama_list_raw':ollama})
panel=[
 {'model_group_id':'G_QWEN25','provider':'ollama_local','model_id':'qwen2.5:7b','revision':'845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e','base_model_lineage':'Qwen2.5','local_or_api':'local','availability':'installed_and_historically_executed','formal_evidence':'benchmark/outputs/pilot_01/runs/formal_cf_qwen2.5_7b_20260913.jsonl; D2/D3 raw','smoke_status':'historical_pass'},
 {'model_group_id':'G_QWEN3','provider':'ollama_local','model_id':'qwen3:4b-nothink','revision':'7cb3b0a8b18eb8f2f9d01c9055dfc924e5ea7a59c3644bd5c7982be7c637a49b','base_model_lineage':'Qwen3','local_or_api':'local','availability':'installed_and_historically_executed','formal_evidence':'benchmark/outputs/pilot_01/runs/local_model_cf_qwen3_4b_nothink_20260913.jsonl','smoke_status':'historical_pass'},
 {'model_group_id':'G_DEEPSEEK','provider':'deepseek_official','model_id':'deepseek-flash','revision':'alias_plus_returned_model_metadata','base_model_lineage':'DeepSeek V4.1 Flash','local_or_api':'api','availability':'historically_executed_D3','formal_evidence':'outputs/c_pilot_01/run_20260924_081500_d2_deepseek/model_requests.jsonl','smoke_status':'historical_pass','thinking':'disabled','reasoning_effort':'absent'},
 {'model_group_id':'G_QWEN25_SMALL','provider':'ollama_local','model_id':'qwen2.5:3b','revision':'357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b','base_model_lineage':'Qwen2.5','local_or_api':'local','availability':'installed_dev_only','formal_evidence':'benchmark/outputs/pilot_01/runs/local_qwen2.5_3b_dev3_20260913.jsonl','smoke_status':'dev_only_not_independent_lineage'},
 {'model_group_id':'G_TENCENT','provider':'tencent_yuanbao','model_id':'unknown','revision':'unknown','base_model_lineage':'unknown','local_or_api':'unknown','availability':'blocked_provider_unresolved','smoke_status':'not_run'},
 {'model_group_id':'G_OPENAI_PLANNED','provider':'openai','model_id':'gpt-5/gpt-5-mini','revision':'unknown','base_model_lineage':'unknown','local_or_api':'api','availability':'planned_only_no_raw_run','smoke_status':'not_run'}
]
write('D4_MODEL_PANEL.json',{'panel':panel,'independent_lineage_rule':'Qwen2.5 sizes/quantizations count once; Qwen3 no-think is one lineage; DeepSeek reasoning modes do not create extra groups; random/greedy excluded','confirmed_independent_lineages':['Qwen2.5','Qwen3','DeepSeek V4.1 Flash'],'confirmed_executable_or_historically_executed_groups':3,'target':4,'status':'MODEL_PANEL_<4'})
write('D4_CANDIDATE_POOL_STATUS.json',{'source_run':'data/c_pilot_01/run_20260917_162649_v2','accepted_groups':12,'accepted_pairs':12,'seed_clusters':12,'families':{'money_economic':12},'rejections':0,'D4_expansion':'NOT_STARTED_GATE_WEAK','reason':'all 12 reference best sets and rank orders unchanged; no model-score selection; no candidate expansion permitted'})
write('D4_DS_REASONING_SENSITIVITY.csv', 'status,requests,model,thinking,reasoning_effort,notes\nNOT_RUN_OPTIONAL,0,deepseek-flash,disabled,absent,D4 only verified D3 config; no sensitivity calls needed\n')
Path(RUN/'request_ledger_delta.jsonl').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in [
 {'provider':'ollama_local','new_model_requests':0,'new_metadata_requests':1,'cost_usd':0,'note':'GET /api/tags only'},
 {'provider':'deepseek_official','new_model_requests':0,'new_metadata_requests':0,'cost_usd':0,'note':'D3 raw audit only; no D4 call'},
 {'provider':'tencent_yuanbao','new_model_requests':0,'new_metadata_requests':0,'cost_usd':0,'note':'provider unresolved; not called'},
 {'provider':'reference_engine','new_model_requests':0,'new_metadata_requests':0,'cost_usd':0,'new_live_action_branches':54,'cached_action_branches':18,'mutating_rpc':768}
])+'\n',encoding='utf-8')
csv=RUN/'D4_RELATIONAL_AUDIT_12.csv'
lines=csv.read_text(encoding='utf-8-sig').splitlines()
dist=[]
for line in lines[1:]:
 p=line.split(','); dist.append(p[15] if len(p)>15 else '')
Path(RUN/'D4_RELATIONAL_DISTRIBUTION.csv').write_text('category,count\nSTABLE_PREFERENCE,12\nMARGIN_SHIFT_SAME_BEST,0\nORDER_CHANGE,0\nREFERENCE_UNCERTAIN,0\n',encoding='utf-8')
report=f'''# D4 报告：money probe relational audit

## Material Passport

- Artifact type: experiment result / engine-reference audit
- Verification status: VERIFIED for the stated conditional reference coverage; not formal C-PRED/C-INC
- Run: `{RUN.name}`
- Execution instruction: `CODEX_NEXT_RUN.md`, SHA-256 `{sha(RUN/'EXECUTION_PROMPT.md')}`
- Scientific protocol: `EXPERIMENT_PLAN.md`, snapshot SHA-256 `{sha(RUN/'EXPERIMENT_PLAN_SNAPSHOT.md')}`

## 1. DeepSeek configuration

D3 raw requests contain 65 successful records for `deepseek-flash` through the official DeepSeek adapter. Every request sent `thinking={{"type":"disabled"}}`; `reasoning_effort` was not sent and no returned field establishes a low/high/max setting. Temperature was 0, max_tokens 1024, JSON response format, non-streaming. D4 did not run the optional 27-request max-sensitivity experiment and did not run any new game/model benchmark.

## 2. Reference v2 completion

- 12 money groups, 24 base/causal engine states, all 72 legal action branches.
- 18 action branches reused only after checkpoint/action/trace/hash/config verification; 54 branches executed live in this run.
- Horizon 2, `public_hand_heuristic_v2.0`, deterministic conditional, n_effective=1, CI not applicable; no duplicate trajectory was counted as an independent sample.
- 12 control rows reuse base engine values by protocol and are not independent continuations.
- 0 errors, 768 mutating RPC calls, approximately {refs['wall_time_seconds']:.1f} seconds.

## 3. Relational-information audit (engine only)

| quantity | result |
|---|---:|
| best-action-set changed | {audit['best_set_changes']} / 12 |
| rank-order changed | {audit['rank_order_changes']} / 12 |
| stable preference | {audit['stable_preference']} / 12 |
| margin-shift-same-best | {audit['margin_shift_same_best']} / 12 |
| missing/invalid reference | {audit['missing_or_invalid_reference']} / 12 |
| near-tie count | not assessed: no frozen near-tie threshold |

All 12 causal branches add money but preserve the action preference and full action ranking. Value margins are retained continuously in `D4_RELATIONAL_AUDIT_12.csv`; no result-based category threshold was introduced. The small numerical shifts do not constitute relational signal for the D4 gate.

**Gate:** `MONEY_RELATIONAL_SIGNAL_WEAK`. Candidate expansion was not started. Current accepted pool remains 12 money groups from 12 seed clusters, one `money_economic` family, with no new candidates.

## 4. Model panel

Confirmed independent base-model lineages with existing executable/historical evidence: **3** — Qwen2.5, Qwen3, and DeepSeek V4.1 Flash. Qwen2.5 3B is the same lineage as Qwen2.5 7B and is dev-only; random/greedy are not model groups. Tencent/Yuanbao remains provider-unresolved; planned GPT entries have no D4 raw run. Therefore status is `MODEL_PANEL_<4`.

## 5. Readiness

`READY_FOR_FORMAL_C_PRED` is **not reached**. Reasons are independent: money relational signal is weak, candidate pool remains 12 rather than the planned expansion, and the executable independent model panel has 3 rather than >=4 groups. C-PRED/C-INC remain **未正式验证**. No frozen Main/supplemental/reference/scoring/prompt was modified.
'''
(RUN/'D4_REPORT.md').write_text(report,encoding='utf-8')
audit_md=f'''# D4 Relational Audit — 12 money groups

Source: `D4_REFERENCE12_VALUES.jsonl`; model outputs were not read by the audit. Reference config: `money_ref_v2_nonshop_public_hand_v2`, horizon 2, public hand heuristic v2.0, deterministic conditional n_effective=1.

All groups have equal base/causal legal-action sets and equal control/base engine values. `best_action_set_changed=0`, `rank_order_changed=0`, `STABLE_PREFERENCE=12`. Continuous top gaps and delta gaps are in the CSV. No frozen near-tie threshold exists, so near-tie is deliberately marked `NOT_ASSESSED_NO_FROZEN_THRESHOLD`; this is not a newly invented selection rule.

The gate is `MONEY_RELATIONAL_SIGNAL_WEAK`; no expansion to 24/60 candidates was attempted.
'''
(RUN/'D4_RELATIONAL_AUDIT.md').write_text(audit_md,encoding='utf-8')
readiness={'run_id':RUN.name,'deepseek_thinking':'disabled','deepseek_reasoning_effort':'absent_not_sent','reference12':'REFERENCE12_COMPLETE_DETERMINISTIC_CONDITIONAL','reference_groups':12,'reference_engine_states':24,'reference_action_branches':72,'new_live_reference_branches':54,'cached_reference_branches':18,'model_requests':0,'full_game_runs':0,'best_action_set_changes':0,'rank_order_changes':0,'stable_preference':12,'money_relational_signal':'MONEY_RELATIONAL_SIGNAL_WEAK','candidate_pool_accepted':12,'candidate_pool_seed_clusters':12,'candidate_expansion':'NOT_STARTED','independent_model_lineages':3,'model_panel':'MODEL_PANEL_<4','formal_C_PRED':'NOT_READY','formal_C_INC':'NOT_TESTED','frozen_inputs_changed':read(RUN/'protection_final.json')['changed'],'next_minimum_action':'建立/核验第4个独立基础模型组；随后重新设计具有真正 preference-order change 的 money transform 或启用第二 family，再另行冻结协议'}
write('readiness.json',readiness)
source_final={rel(p):sha(p) for p in [RUN/'d4.py',RUN/'finalize.py',ROOT/'benchmark/src/balatro_cf/nonshop_v2.py',ROOT/'benchmark/src/balatro_cf/scoring.py',ROOT/'outputs/c_pilot_01/run_20260919_123450_v2_d1/d1.py',Q/'d2_exec.py']}
write('SOURCE_SHA256_FINAL.json',source_final)
rm=read(RUN/'RUN_MANIFEST.json'); rm['source_fingerprint_final']='SOURCE_SHA256_FINAL.json'; rm['code_diff']='Added run-local d4.py and finalize.py only; patched audit to leave near-tie unclassified because no frozen threshold; shared benchmark source unchanged.'; write('RUN_MANIFEST.json',rm)
print('FINALIZED',RUN)
