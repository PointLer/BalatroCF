"""Read-only D2 reanalysis; writes derived evidence only into this D3 run."""
from pathlib import Path
from dataclasses import replace
from collections import Counter
from statistics import mean, median
from datetime import datetime, timezone
import csv, hashlib, json, math, sys, subprocess

RUN=Path(__file__).resolve().parent
ROOT=RUN.parents[1]
Q=ROOT/'outputs/c_pilot_01/run_20260922_224757_d2'
D=ROOT/'outputs/c_pilot_01/run_20260924_081500_d2_deepseek'
sys.path.insert(0,str(ROOT/'benchmark/src'))
from balatro_cf.nonshop_v2 import current_blind,public_state
from balatro_cf.canonical import state_hash,reverse_mapping_order,diff_paths
from balatro_cf.schemas import GameCase,ActionSpec,action_key
from balatro_cf.scoring import normalized_decision_regret
from balatro_cf.agents import _prompt,SYSTEM_PROMPT

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def shat(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def rows(p): return [json.loads(s) for s in Path(p).read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def rel(p):
    try:return Path(p).relative_to(ROOT).as_posix()
    except ValueError:return str(p)
def ref(p,line=None):return rel(p)+(f':{line}' if line else '')
def write(name,data): (RUN/name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def csvout(name,data):
    fields=list(dict.fromkeys(k for row in data for k in row))
    with (RUN/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for row in data:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in row.items()})

def main():
    tracked=list(Q.rglob('*'))+list(D.rglob('*'))+list((ROOT/'data').rglob('*'))+list((ROOT/'checkpoints/c_pilot_01/run_20260917_162649_v2').rglob('*'))
    tracked=[p for p in tracked if p.is_file() and '__pycache__' not in p.parts]
    before={rel(p):sha(p) for p in tracked}
    write('INPUT_SHA256.json',before)
    audits={}
    for name,key in [('environment_audit.json','current_sha256'),('protected_history_audit.json','current_sha256'),('source_audit.json','actual')]:
        checks=[]
        for r in read(Q/name):
            p=Path(r['path']);p=p if p.is_absolute() else ROOT/p
            actual=sha(p) if p.exists() else None
            checks.append({'path':str(p),'expected':r[key],'actual':actual,'match':actual==r[key].lower()})
        audits[name]=checks
    write('protection_environment_audit.json',audits)
    ctrl=sha(ROOT/'benchmark/src/balatro_cf/nonshop_v2.py')
    assert all(r['match'] for r in audits['source_audit.json'])
    sources={rel(p):sha(p) for p in (ROOT/'benchmark/src/balatro_cf').glob('*.py')}
    for p in [ROOT/'outputs/c_pilot_01/run_20260919_123450_v2_d1/d1.py',Q/'d2_exec.py',D/'deepseek_d2.py']:
        sources[rel(p)]=sha(p)
    write('SOURCE_SHA256.json',sources)
    allgames=[]; timeline=[]; reuse=[]
    for folder in (Q,D):
        requests=rows(folder/'model_requests.jsonl')
        for gi,g in enumerate(rows(folder/'game_results.jsonl'),1):
            game=folder/'games'/g['game_id']; trace=rows(game/'trace.jsonl')
            start=read(game/'start_gamestate.json'); end=read(game/'terminal_gamestate.json')
            rpc=rows(game/'rpc.jsonl');start_rpc=next((i,r) for i,r in enumerate(rpc,1) if r['method']=='start')
            assert (start['seed'],start['deck'],start['stake'])==(g['seed'],'RED','WHITE')
            assert start_rpc[1]['params']=={'deck':'RED','stake':'WHITE','seed':g['seed']}
            assert start_rpc[1]['response']==start
            assert g['controller_sha256']==ctrl
            assert end['state']=='GAME_OVER' and not end['won'] and g['outcome']=='loss'
            defeats=[]; entered=[]; shops=0; lastcombat=None; skips=0; eventids=set()
            for li,t in enumerate(trace,1):
                b,a=t['before'],t['after'];act=t['action'];ev=t.get('event')
                if li>1:assert state_hash(trace[li-2]['after'])==state_hash(b)
                assert state_hash(b)==t['before_hash'] and state_hash(a)==t['after_hash']
                if b.get('state')=='SELECTING_HAND':lastcombat=(b,li)
                if act['action']=='select':
                    entered.append({'ante':a['ante_num'],'round':a['round_num'],'blind':current_blind(a),'trace_line':li})
                if act['action']=='skip':skips+=1
                if a.get('state')=='SHOP' and b.get('state')!='SHOP':shops+=1
                if ev:
                    assert ev['event_id'] not in eventids;eventids.add(ev['event_id'])
                    record={'seed':g['seed'],'system':g['shop_policy'],'event':ev['event'],
                            'raw_event':ev,'trace':ref(game/'trace.jsonl',li)}
                    if ev['event']=='defeated_blind':
                        assert lastcombat is not None
                        combat,cl=lastcombat
                        record.update(combat_ante=combat['ante_num'],combat_round=combat['round_num'],
                                      combat_blind=current_blind(combat),combat_source=ref(game/'trace.jsonl',cl),
                                      settlement_ante=ev['ante'])
                        defeats.append(record)
                    timeline.append(record)
            assert len(defeats)==g['defeated_blinds'] and skips==g['skip_count']
            assert len(entered)==len(defeats)+1
            shoptrace=[t for t in trace if t['before']['state']=='SHOP']
            assert len(shoptrace)==g['shop_calls']
            system='DEEPSEEK_API' if folder==D else ('QWEN_LOCAL' if g['shop_policy']=='qwen2.5:7b' else 'GREEDY_SHOP')
            req=[r for r in requests if r['scope']==g['game_id']]
            assert len(req)==g['llm_requests']
            if system!='GREEDY_SHOP':
                assert len(req)==len(shoptrace)
                for t,r in zip(shoptrace,req):
                    assert r['chosen_action']==t['action'] and r.get('error') is None
                    assert t['decision']['request_id']==r['request_id']
                    if system=='QWEN_LOCAL':
                        assert r['request']['options']=={'temperature':0,'top_p':1,'seed':0,'num_ctx':16384,'num_predict':1024}
                        assert r['request']['messages'][0]['content']==SYSTEM_PROMPT
                    else:
                        assert r['request']['thinking']=={'type':'disabled'} and r['request']['temperature']==0
            else:assert all(t['decision']['policy']=='cheapest_affordable_then_next_round' for t in shoptrace)
            assert all(t['decision'].get('controller')=='public_hand_heuristic_v2.0' for t in trace if t['before']['state']!='SHOP')
            boss=[e for e in defeats if e['combat_blind'].get('type')=='BOSS']
            maxante=max(s.get('ante_num',0) for t in trace for s in [t['before'],t['after']])
            final=lastcombat[0];fb=current_blind(final)
            record={'seed':g['seed'],'system':system,'model_id':g['shop_policy'],
              'deck':'红色牌组','stake':'白注','deck_raw':start['deck'],'stake_raw':start['stake'],
              'start_ante':start['ante_num'],'max_ante_reached':maxante,'blinds_entered':len(entered),
              'boss_blinds_defeated':len(boss),'defeated_blinds':len(defeats),'skipped_blinds':skips,
              'defeated_ante_sequence':[e['combat_ante'] for e in defeats],
              'defeated_blind_sequence':[e['combat_blind'].get('name') for e in defeats],
              'blind_timeline_evidence':ref(RUN/'blind_timeline_derived.jsonl'),
              'shops_entered':shops,'shop_decisions':len(shoptrace),'model_requests':len(req),
              'final_ante':final['ante_num'],'last_blind':fb.get('name'),'final_blind_key':fb.get('slot'),
              'last_blind_score':end['round']['chips'],'last_blind_target':fb.get('score'),
              'game_result':g['outcome'],'termination_reason':'natural_loss',
              'ante8_boss_defeated':any(e['combat_ante']==8 for e in boss),'endless_entered':False,
              'input_tokens':sum(r.get('input_tokens',0) or 0 for r in req),'output_tokens':sum(r.get('output_tokens',0) or 0 for r in req),
              'wall_time':g['wall_time_seconds'],'api_cost':None if system=='DEEPSEEK_API' else 0,
              'api_cost_status':'not_returned' if system=='DEEPSEEK_API' else 'local_no_api_charge',
              'api_cost_estimated_peak':sum(r.get('estimated_cost_usd_peak',0) for r in req),
              'source_run_id':folder.name,'start_evidence':ref(game/'rpc.jsonl',start_rpc[0]),
              'trace_evidence':ref(game/'trace.jsonl'),'result_evidence':ref(folder/'game_results.jsonl',gi),
              'terminal_evidence':ref(game/'terminal_gamestate.json'),'controller_sha256':ctrl}
            assert maxante==g['highest_ante']
            allgames.append(record)
            reuse.append({'game_id':g['game_id'],'reused':True,'raw_start_verified':True,'trace_chain_verified':True,
                          'shared_controller_verified':True,'shop_no_fallback_verified':True,'model_requests_matched':True,
                          'game_limits_source':'d1.py full_game: 900s, 1000 mutating RPC, 50 shop attempts',
                          'historical_environment_attestation':'D2 environment_audit plus current check; DeepSeek run lacks separate contemporaneous full environment manifest'})
    assert len(allgames)==9
    order={'GREEDY_SHOP':0,'QWEN_LOCAL':1,'DEEPSEEK_API':2}
    allgames.sort(key=lambda r:(r['seed'],order[r['system']]))
    csvout('D3_PAIRED_GAME_RESULTS.csv',allgames)
    csvout('D3_GAME_TRACE_SUMMARY.csv',allgames)
    (RUN/'blind_timeline_derived.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in timeline),encoding='utf-8')
    write('reuse_audit.json',reuse)
    write('game_system_summary.json',[{'system':s,'n':3,'mean_defeated':mean(r['defeated_blinds'] for r in allgames if r['system']==s),'median_defeated':median(r['defeated_blinds'] for r in allgames if r['system']==s)} for s in order])

    cases={r['case_id']:GameCase.from_dict(r) for r in read(Q/'selected_cases.json')}
    refs={r['case_id']:r for r in rows(Q/'reference_v2_values.jsonl')}
    outcomemap={(r['case_id'],r['action_key']):(i,r) for i,r in enumerate(rows(Q/'reference_v2_outcomes.jsonl'),1)}
    local=[];requestaudit=[]
    for folder,model in [(Q,'qwen2.5:7b'),(D,'deepseek-flash')]:
        dec=rows(folder/'local_decisions.jsonl');reqs=rows(folder/'model_requests.jsonl');reqmap={r['request_id']:r for r in reqs}
        rpc=rows(folder/'local_rpc.jsonl');restores=[(i,r['response']) for i,r in enumerate(rpc,1) if r['method']=='gamestate']
        assert len(dec)==len(restores)==27
        for di,(r,(ri,state)) in enumerate(zip(dec,restores),1):
            c=cases[r['case_id']];obs=public_state(state)
            assert state_hash(state)==c.checkpoint_hash
            if c.variant=='control':obs=reverse_mapping_order(obs)
            text=_prompt(replace(c,state_before=obs));request=reqmap[r['metadata']['request_id']]
            if folder==Q:assert text==request['request']['messages'][1]['content']
            else:assert shat(text)==request['prompt_hash']
            reference_id=c.pair_id+'-'+('base' if c.variant=='control' else c.variant)
            reference=refs[reference_id];values={k:v['mean_value'] for k,v in reference['estimates'].items()}
            assert set(values)=={action_key(a) for a in c.legal_actions}
            for k,v in values.items():
                oi,out=outcomemap[(reference_id,k)]
                assert v is not None and out['error'] is None and out['value']==v
                assert (Q/out['trace']).is_file()
            chosen=ActionSpec.from_dict(r['action']);best=max(values.values())
            regret=normalized_decision_regret(values,chosen)
            a=action_key(chosen)
            base=cases[c.pair_id+'-base']
            shop=state.get('shop',{}).get('cards',[])
            index=chosen.arguments.get('card');chosen_label=shop[index].get('label') if isinstance(index,int) else 'leave shop'
            local.append({'group_id':c.pair_id,'case_id':c.case_id,'variant':c.variant,'money':state['money'],
              'base_money':base.state_before['money'],'repeat_id':r['repeat_id'],'model_id':model,'chosen_action':a,
              'chosen_item_label':chosen_label,'reference_best_actions':[k for k,v in values.items() if math.isclose(v,best,abs_tol=1e-12)],
              'chosen_action_Q':values[a],'best_Q':best,'worst_Q':min(values.values()),'action_values':values,
              'normalized_regret':regret,'local_quality':1-regret,'legal':r['legal'],'executed':r['executed'],
              'control_semantically_equal_to_base':state_hash(c.state_before)==state_hash(base.state_before) if c.variant=='control' else None,
              'reference_uncertainty':'deterministic_conditional; n_effective=1; CI=N/A; not future-expectation estimate',
              'reference_id':reference['reference_id'],'decision_evidence':ref(folder/'local_decisions.jsonl',di),
              'restore_evidence':ref(folder/'local_rpc.jsonl',ri),'reference_evidence':ref(Q/'reference_v2_values.jsonl'),
              'chosen_reference_trace':ref(Q/outcomemap[(reference_id,a)][1]['trace']),
              'prompt_hash':shat(text),'observation_hash':state_hash(obs),'candidate_actions':[x.to_dict() for x in c.legal_actions]})
            requestaudit.append({'model':model,'case_id':c.case_id,'repeat_id':r['repeat_id'],'prompt_hash':shat(text),
                                 'state_hash':state_hash(obs),'request_verified':True})
    csvout('D3_LOCAL_CASE_BREAKDOWN.csv',local)
    comparisons=[];groups=[]
    for model in ['qwen2.5:7b','deepseek-flash']:
        m=[r for r in local if r['model_id']==model];slot={(r['group_id'],r['variant'],r['repeat_id']):r for r in m}
        changes=[];controls=[]
        for gid in sorted({r['group_id'] for r in m}):
            b=[slot[(gid,'base',i)] for i in range(3)];c=[slot[(gid,'causal',i)] for i in range(3)];ctl=[slot[(gid,'control',i)] for i in range(3)]
            change=[x['chosen_action']!=y['chosen_action'] for x,y in zip(b,c)];stable=[x['chosen_action']==y['chosen_action'] for x,y in zip(b,ctl)]
            changes.extend(change);controls.extend(stable)
            groups.append({'model':model,'group_id':gid,'base_money':b[0]['money'],'causal_money':c[0]['money'],
              'base_expected_preference':b[0]['reference_best_actions'],'causal_expected_preference':c[0]['reference_best_actions'],
              'did_reference_order_change':sorted(b[0]['action_values'],key=b[0]['action_values'].get)!=sorted(c[0]['action_values'],key=c[0]['action_values'].get),
              'did_reference_best_change':b[0]['reference_best_actions']!=c[0]['reference_best_actions'],
              'did_model_action_change':change,'control_action_same_as_base':stable,
              'base_actions':dict(Counter(r['chosen_action'] for r in b)),'causal_actions':dict(Counter(r['chosen_action'] for r in c)),
              'base_quality':mean(r['local_quality'] for r in b),'causal_quality':mean(r['local_quality'] for r in c),
              'quality_change_base_to_causal':mean(r['local_quality'] for r in c)-mean(r['local_quality'] for r in b)})
        comparisons.append({'model':model,**{v:mean(r['local_quality'] for r in m if r['variant']==v) for v in ['base','causal','control']},
            'overall':mean(r['local_quality'] for r in m),'legal_rate':mean(r['legal'] for r in m),
            'base_to_causal_action_change':sum(changes)/len(changes),'control_consistency':sum(controls)/len(controls),
            'paired_repeat_denominator':9,'unique_group_denominator':3})
    csvout('D3_LOCAL_TWO_MODEL_COMPARISON.csv',comparisons)
    csvout('D3_LOCAL_GROUP_INTERPRETATION.csv',groups)
    for gid in cases:
        q=[x for x in requestaudit if x['model']=='qwen2.5:7b' and x['case_id']==gid]
        d=[x for x in requestaudit if x['model']=='deepseek-flash' and x['case_id']==gid]
        assert [x['prompt_hash'] for x in q]==[x['prompt_hash'] for x in d]
    write('request_reference_audit.json',{'requests':requestaudit,'cross_model_prompt_match':'27/27','scored':54,'reference_actions':18,
          'reference_best_flips':sum(g['did_reference_best_change'] for g in groups if g['model']=='deepseek-flash')})
    changed=[p for p,h in before.items() if sha(ROOT/p)!=h]
    assert not changed
    write('readiness.json',{'outcome_range':'OUTCOME_RANGE_USABLE','local_probe_range':'LOCAL_PROBE_RANGE_USABLE',
          'scope':'development conditional action-quality range only; no reference-best flips in these three groups',
          'C_PRED':'NOT_TESTED','C_INC':'NOT_TESTED','games_reused':9,'new_games':0,'new_Qwen_requests':0,'new_DeepSeek_requests':0,
          'protected_inputs_checked':len(before),'protected_inputs_changed':changed,'formal_ready':False,
          'next_stage':'May plan expansion and independent model recruitment; formal C comparison still blocked by candidate size, model groups, held-out labels, split/stopping freeze',
          'seed_registry':'OVERLAP_UNCHECKED; permanently dev exposed'})
    write('provider_inventory.json',{'deepseek':{'provider':'deepseek_official','model_id':'deepseek-flash','new_requests':0,
          'evidence':'outputs/run_20260924_000001_provider_discovery/deepseek_model_list.json'},
          'yuanbao':{'status':'YUANBAO_PROVIDER_UNRESOLVED','new_requests':0,'basis':'existing protected config/source audit contains label and credential but no unique provider; no endpoint guessed'}})
    (RUN/'request_ledger_delta.jsonl').write_text(''.join(json.dumps({'provider':p,'new_model_requests':0,'new_metadata_requests':0,'new_cost':0})+'\n' for p in ['ollama','deepseek','yuanbao']),encoding='utf-8')
    write('RUN_MANIFEST.json',{'run_id':RUN.name,'time':datetime.now(timezone.utc).isoformat(),'cwd':str(ROOT),
          'execution':{'path':str(ROOT/'Balatro_CF_CODEX_NEXT_RUN_D3.md'),'version':'v1.0 2026-09-24','sha256':sha(RUN/'EXECUTION_PROMPT.md')},
          'source_fingerprint_file':'SOURCE_SHA256.json','input_fingerprint_file':'INPUT_SHA256.json',
          'environment_audit_file':'protection_environment_audit.json','controller_sha256':ctrl,'git':'not_initialized',
          'mode':'offline evidence reanalysis, no live mutation or inference','command':f'python {rel(Path(__file__))}',
          'expected_outputs':'D3 reports and derived tables','model_caps':{'Qwen':30,'DeepSeek':5},'actual_new_requests':0,
          'historical_manifest_issue':'DeepSeek prior RUN_MANIFEST shows --local --games, but entrypoint accepts positional local or games; exact historical shell argv cannot be certified from that manifest alone',
          'status':'DERIVED_AUDIT_COMPLETE'})
    print(json.dumps({'games':len(allgames),'model_comparison':comparisons,'group_details':groups,'environment_matches':sum(r['match'] for r in audits['environment_audit.json']),'protected':len(before)},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
