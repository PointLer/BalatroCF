"""D4 bounded reference migration and engine-only relational audit.

Reuses the D1 continuation unchanged. Never calls a model or changes a case.
"""
from pathlib import Path
import csv, hashlib, importlib.util, json, math, sys, time
from datetime import datetime, timezone
from copy import deepcopy

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[1]
Q = ROOT / 'outputs/c_pilot_01/run_20260922_224757_d2'
D = ROOT / 'outputs/c_pilot_01/run_20260924_081500_d2_deepseek'
DATA = ROOT / 'data/c_pilot_01/run_20260917_162649_v2/candidate_cases.json'
sys.path.insert(0, str(ROOT / 'benchmark/src'))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('d1', ROOT / 'outputs/c_pilot_01/run_20260919_123450_v2_d1/d1.py')
d1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d1)
d1.ROOT, d1.RUN = ROOT, RUN

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def rows(p): return [json.loads(s) for s in Path(p).read_text(encoding='utf-8-sig').splitlines() if s.strip()] if Path(p).exists() else []
def write(n, x): d1.write(n, x)
def append(n, x): d1.append(n, x)
def rel(p):
    try: return Path(p).relative_to(ROOT).as_posix()
    except ValueError: return str(p)
def csvout(n, data):
    with (RUN/n).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in data for k in r)))
        w.writeheader()
        for r in data: w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()})

def cases():
    cs = [d1.GameCase.from_dict(c) for c in read(DATA)]
    for c in cs:
        c.checkpoint_path = str(ROOT/'checkpoints/c_pilot_01/run_20260917_162649_v2'/f"{c.pair_id}-{'base' if c.variant=='control' else c.variant}.jkr")
    return cs

def prepare():
    assert not (RUN/'RUN_MANIFEST.json').exists(), 'Never overwrite prior initialization'
    (RUN/'EXECUTION_PROMPT.md').write_bytes((ROOT/'CODEX_NEXT_RUN.md').read_bytes())
    (RUN/'EXPERIMENT_PLAN_SNAPSHOT.md').write_bytes((ROOT/'EXPERIMENT_PLAN.md').read_bytes())
    checks = {}
    for name, key in [('environment_audit.json','current_sha256'),('protected_history_audit.json','current_sha256'),('source_audit.json','actual')]:
        result=[]
        for r in read(Q/name):
            p=Path(r['path']); p=p if p.is_absolute() else ROOT/p
            actual=sha(p) if p.exists() else None
            result.append({'path':str(p),'expected':r[key].lower(),'actual':actual,'match':actual==r[key].lower()})
        checks[name]=result
    write('protection_environment_audit.json',checks)
    assert all(r['match'] for rs in checks.values() for r in rs), 'Frozen environment/source/history drift'
    tracked = [p for directory in [Q,D,ROOT/'data',ROOT/'checkpoints/c_pilot_01/run_20260917_162649_v2'] for p in directory.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    write('INPUT_SHA256.json',{rel(p):sha(p) for p in tracked})
    sources = list((ROOT/'benchmark/src/balatro_cf').glob('*.py'))+[Path(__file__),ROOT/'outputs/c_pilot_01/run_20260919_123450_v2_d1/d1.py',Q/'d2_exec.py']
    write('SOURCE_SHA256.json',{rel(p):sha(p) for p in sources})
    cs=cases(); assert len(cs)==36 and len({c.pair_id for c in cs})==12
    write('checkpoint_file_hashes.json',[{'case_id':c.case_id,'checkpoint_path':c.checkpoint_path,'state_hash':c.checkpoint_hash,'file_sha256':sha(c.checkpoint_path)} for c in cs])
    for pid in sorted({c.pair_id for c in cs}):
        b,c,k=[next(x for x in cs if x.pair_id==pid and x.variant==v) for v in ('base','causal','control')]
        assert d1.state_hash(b.state_before)==b.checkpoint_hash
        assert d1.state_hash(c.state_before)==c.checkpoint_hash
        assert b.checkpoint_hash==k.checkpoint_hash
        assert {d1.action_key(a) for a in b.legal_actions}=={d1.action_key(a) for a in c.legal_actions}=={d1.action_key(a) for a in k.legal_actions}
    m=read(Q/'reference_v2_manifest.json')
    assert m['controller_sha256']==sha(ROOT/'benchmark/src/balatro_cf/nonshop_v2.py')
    assert (m['horizon'],m['continuations_per_action'],m['reference_type'])==(2,1,'deterministic_conditional')
    write('D4_REFERENCE12_MANIFEST.json',{'reference_config':m,'config_source':rel(Q/'reference_v2_manifest.json'),'config_sha256':sha(Q/'reference_v2_manifest.json'),
          'target_groups':12,'target_engine_states':24,'target_action_continuations':sum(len(c.legal_actions) for c in cs if c.variant!='control'),
          'control_rule':'reuse base engine values, never count as independent continuation','status':'PREPARED','reference_id':m['reference_id'],
          'time_cap_seconds':3600,'checkpoint_file_hashes':'checkpoint_file_hashes.json','uncertainty':'conditional point values only; n_effective=1; CI not applicable; no formal inference'})
    write('RUN_MANIFEST.json',{'run_id':RUN.name,'started_at':now(),'cwd':str(ROOT),'execution_path':str(ROOT/'CODEX_NEXT_RUN.md'),
          'execution_version':'D4 v1.0 2026-09-25','execution_sha256':sha(RUN/'EXECUTION_PROMPT.md'),'source_fingerprint':'SOURCE_SHA256.json',
          'protected_fingerprint':'INPUT_SHA256.json','new_model_requests_planned':0,'new_full_games':0,'reference_wall_cap_seconds':3600,
          'commands':['python -u '+rel(Path(__file__))+' prepare','python -u '+rel(Path(__file__))+' reference','python -u '+rel(Path(__file__))+' audit'],
          'stopping':['drift','checkpoint restore mismatch','reference error','3600s reference budget','D4-R: no best-set or rank-order changes means no expansion'],
          'code_change':'run-local orchestration only; shared controller/scoring/protocol unchanged','git':'not assumed; source hashes supplied',
          'conflict_resolution':'D4 explicitly supersedes D2 three-group scope for reference only; frozen continuation, horizon, values unchanged'})
    requests=rows(D/'model_requests.jsonl')
    configs={json.dumps({k:r['request'].get(k,'NOT_SENT') for k in ['model','thinking','reasoning_effort','temperature','top_p','max_tokens','stream','response_format']},sort_keys=True) for r in requests}
    write('D4_DEEPSEEK_CONFIG_AUDIT.json',{'request_rows':len(requests),'unique_configs':[json.loads(x) for x in sorted(configs)],
          'returned_model_ids':sorted({r.get('response',{}).get('model','unknown') for r in requests}),
          'provider':'deepseek_official','base_url':'https://api.deepseek.com','api':'chat/completions','source':rel(D/'model_requests.jsonl'),
          'source_sha256':sha(D/'model_requests.jsonl'),'version_pin':'alias + returned metadata; not independently pinned weights',
          'sensitivity':'NOT_RUN_OPTIONAL; fixed adapter sets disabled, no need to refactor or spend for required configuration audit'})
    print('PREPARED',RUN.name,flush=True)

def reference():
    manifest=read(RUN/'D4_REFERENCE12_MANIFEST.json')
    assert manifest['status']=='PREPARED', 'No automatic retry or overwrite'
    for p,h in read(RUN/'SOURCE_SHA256.json').items(): assert sha(ROOT/p)==h
    client=d1.LoggedRPC('runtime_check.jsonl',None,1000)
    health=client.health(); discovery=client.call('rpc.discover'); initial=client.gamestate()
    write('runtime_check.json',{'health':health,'initial_state':initial,'discovery':discovery})
    # Do not replace a private game. Only the recorded D2 terminal session is permitted.
    assert initial.get('state') in {'GAME_OVER','MENU'} and initial.get('seed') in {'D2G269A3',None}, 'Unrecognized active game; preserve it'
    cs=cases(); byid={c.case_id:c for c in cs}; outmap={(r['case_id'],r['action_key']):r for r in rows(Q/'reference_v2_outcomes.jsonl')}
    vals=[]; reused=0
    for r in rows(Q/'reference_v2_values.jsonl'):
        c=byid[r['case_id']]
        assert r['checkpoint_hash']==c.checkpoint_hash and r['reference_id']==manifest['reference_id']
        assert set(r['estimates'])=={d1.action_key(a) for a in c.legal_actions}
        for key,e in r['estimates'].items():
            o=outmap[(c.case_id,key)];trace=Q/o['trace']; assert trace.exists() and o['error'] is None and o['value']==e['mean_value']
            trace_rows=rows(trace)
            restored=next(t['response'] for t in trace_rows if t['method']=='gamestate')
            assert d1.state_hash(restored)==c.checkpoint_hash
            append('reference_provenance.jsonl',{'case_id':c.case_id,'action_key':key,'source':'D2_CACHE','outcome_source':rel(Q/'reference_v2_outcomes.jsonl'),'trace':rel(trace),'trace_sha256':sha(trace),'checkpoint_hash':c.checkpoint_hash})
            reused+=1
        r=deepcopy(r);r['provenance_source']=rel(Q/'reference_v2_values.jsonl');vals.append(r);append('D4_REFERENCE12_VALUES.jsonl',r)
    start=time.monotonic();deadline=start+3600;new=0;steps=0;errors=[]
    manifest.update(status='RUNNING',started_at=now(),cached_actions=reused)
    write('D4_REFERENCE12_MANIFEST.json',manifest)
    try:
        for c in cs:
            if c.variant=='control' or any(x['case_id']==c.case_id for x in vals): continue
            estimates={}
            for ai,action in enumerate(c.legal_actions):
                if time.monotonic()>=deadline: raise d1.BudgetStop('reference_3600s')
                trace=f'reference_traces/{c.case_id}_{ai:02d}_deterministic.jsonl'
                rc=d1.LoggedRPC(trace,deadline,1000);t=time.monotonic();outcome=None
                rc.load(c.checkpoint_path);state=rc.gamestate()
                assert d1.state_hash(state)==c.checkpoint_hash, 'checkpoint restore mismatch '+c.case_id
                restore_seconds=time.monotonic()-t
                rc.execute(action.action,action.arguments)
                outcome=d1.continuation(rc)
                if outcome.error: raise RuntimeError(outcome.error)
                record={'reference_id':manifest['reference_id'],'case_id':c.case_id,'pair_id':c.pair_id,'variant':c.variant,'action_key':d1.action_key(action),
                        'rollout_index':0,'n_effective':1,'reference_type':'deterministic_conditional','value':outcome.value,'error':None,
                        'cleared_two_blinds':outcome.cleared_two_blinds,'terminal_chip_ratio':outcome.terminal_chip_ratio,'normalized_economy':outcome.normalized_economy,
                        'trace':trace,'trace_sha256':sha(RUN/trace),'checkpoint_hash':c.checkpoint_hash,'checkpoint_file_sha256':sha(c.checkpoint_path),
                        'wall_time_seconds':time.monotonic()-t,'restore_seconds':restore_seconds,'mutating_rpc_count':rc.mutations}
                append('reference_v2_outcomes.jsonl',record)
                append('reference_provenance.jsonl',{**record,'source':'D4_LIVE','trace':rel(RUN/trace)})
                estimates[d1.action_key(action)]={'mean_value':outcome.value,'ci_low':None,'ci_high':None,'n_raw':1,'n_effective':1,'replay_stable':'not_tested_single_replay','failures':0}
                new+=1;steps+=rc.mutations
                print('REFERENCE',c.case_id,d1.action_key(action),outcome.value,'new',new,'seconds',round(time.monotonic()-start,1),flush=True)
            r={'reference_id':manifest['reference_id'],'case_id':c.case_id,'pair_id':c.pair_id,'variant':c.variant,'checkpoint_hash':c.checkpoint_hash,'estimates':estimates,
               'ci_qualified':False,'uncertainty_status':'deterministic_conditional','provenance_source':rel(RUN/'reference_v2_outcomes.jsonl')}
            vals.append(r);append('D4_REFERENCE12_VALUES.jsonl',r)
    except Exception as e:
        errors.append(f'{type(e).__name__}: {e}');print('STOP',errors[-1],flush=True)
    for c in cs:
        if c.variant!='control': continue
        b=next((r for r in vals if r['case_id']==c.pair_id+'-base'),None)
        if b:
            r={**deepcopy(b),'case_id':c.case_id,'variant':'control','engine_value_reuse_of':b['case_id'],'additional_independent_continuations':0}
            append('D4_REFERENCE12_VALUES.jsonl',r)
    complete=len(vals)==24 and not errors
    manifest.update(status='POINT_VALUES_COMPLETE_DETERMINISTIC' if complete else 'REFERENCE_PARTIAL',completed_engine_states=len(vals),completed_groups=sum(all(any(r['case_id']==pid+'-'+v for r in vals) for v in ['base','causal']) for pid in {c.pair_id for c in cs}),
                    cached_actions=reused,new_actions=new,mutating_rpc_count=steps,wall_time_seconds=time.monotonic()-start,finished_at=now(),errors=errors,
                    qualified_formal=False,all_candidate_actions_run=complete)
    write('D4_REFERENCE12_MANIFEST.json',manifest)
    print('REFERENCE_DONE',json.dumps(manifest,ensure_ascii=False),flush=True)

def rankset(values):
    levels=[]
    for a in sorted(values,key=lambda a:(-values[a],a)):
        if levels and math.isclose(values[a],values[levels[-1][0]],abs_tol=1e-12):levels[-1].append(a)
        else: levels.append([a])
    return [sorted(x) for x in levels]

def audit():
    rs={r['case_id']:r for r in rows(RUN/'D4_REFERENCE12_VALUES.jsonl')};result=[]
    for pid in sorted({c.pair_id for c in cases()}):
        cbase=next(c for c in cases() if c.case_id==pid+'-base')
        b,c=[rs.get(pid+'-'+v) for v in ['base','causal']]
        if not b or not c:
            result.append({'group_id':pid,'category':'REFERENCE_UNCERTAIN','reason':'missing reference_v2','best_action_set_changed':None,'rank_order_changed':None});continue
        bv,cv=[{k:e['mean_value'] for k,e in x['estimates'].items()} for x in [b,c]]
        if any(v is None for d in [bv,cv] for v in d.values()):raise ValueError('Missing action value')
        br,cr=rankset(bv),rankset(cv)
        def gap(v):
            q=sorted(v.values(),reverse=True);return q[0]-q[1]
        bg,cg=gap(bv),gap(cv)
        order=br!=cr;change=br[0]!=cr[0]
        category='ORDER_CHANGE' if order else ('MARGIN_SHIFT_SAME_BEST' if not math.isclose(bg,cg,abs_tol=1e-12) else 'STABLE_PREFERENCE')
        result.append({'group_id':pid,'seed':cbase.seed,'base_best_action_set':br[0],'causal_best_action_set':cr[0],
                       'best_action_set_changed':change,'base_top1_top2_gap':bg,'causal_top1_top2_gap':cg,'delta_top_gap':cg-bg,
                       'action_rank_order_base':br,'action_rank_order_causal':cr,'rank_order_changed':order,
                       'near_tie_base':'NOT_ASSESSED_NO_FROZEN_THRESHOLD','near_tie_causal':'NOT_ASSESSED_NO_FROZEN_THRESHOLD',
                       'reference_uncertainty':'deterministic_conditional;n_effective=1;CI=N/A;future-distribution uncertainty not estimated',
                       'legal_action_set_equal':set(bv)==set(cv),'category':category,'base_Q':bv,'causal_Q':cv,
                       'value_deltas':{a:cv[a]-bv[a] for a in bv},'control_equal_base':rs[pid+'-control']['estimates']==b['estimates']})
    csvout('D4_RELATIONAL_AUDIT_12.csv',result)
    summary={'groups':12,'complete':sum(r['category']!='REFERENCE_UNCERTAIN' for r in result),'best_set_changes':sum(r.get('best_action_set_changed') is True for r in result),
             'rank_order_changes':sum(r.get('rank_order_changed') is True for r in result),'stable_preference':sum(r['category']=='STABLE_PREFERENCE' for r in result),
             'margin_shift_same_best':sum(r['category']=='MARGIN_SHIFT_SAME_BEST' for r in result),'missing_or_invalid_reference':sum(r['category']=='REFERENCE_UNCERTAIN' for r in result),
             'near_tie_groups':'NOT_ASSESSED_NO_FROZEN_THRESHOLD',
             'statistical_future_uncertainty_unestimated':12,'threshold_source':'No frozen near-tie threshold; continuous top gaps and rank changes reported. Best-set ties use math.isclose(abs_tol=1e-12) only.',
             'model_results_used':False}
    summary['gate']='REFERENCE_PARTIAL' if summary['complete']<12 else ('MONEY_RELATIONAL_SIGNAL_USABLE' if summary['best_set_changes'] or summary['rank_order_changes'] else 'MONEY_RELATIONAL_SIGNAL_WEAK')
    write('relational_summary.json',summary)
    protected={p:sha(ROOT/p)==h for p,h in read(RUN/'INPUT_SHA256.json').items()}
    write('protection_final.json',{'count':len(protected),'changed':[p for p,ok in protected.items() if not ok]})
    assert all(protected.values())
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__': {'prepare':prepare,'reference':reference,'audit':audit}[sys.argv[1]]()
