"""R1 diagnostics and kappa-stratified sensitivity for the R0 bridge.

This module imports the exact R0 environment/policy/oracle implementation. It
does not call LLMs, APIs, Balatro, RPC, or a second simulator.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import os
import platform
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
R0_ROOT = PROJECT / 'outputs/egcpd/r0/run_20261009_r0_v3'
R0_CONFIRM = R0_ROOT / 'confirm'
R0_CODE = PROJECT / 'outputs/egcpd/r0/r0_experiment.py'
spec = importlib.util.spec_from_file_location('r0_impl', R0_CODE)
r0 = importlib.util.module_from_spec(spec)
assert spec and spec.loader
sys.modules['r0_impl'] = r0
spec.loader.exec_module(r0)

R1_VERSION = 'R1-mechanism-strength-v1.0'
R1_METHODS = ('TRAIN-MEAN', 'O-RAND', 'O-CRS', 'CF-RAND-MEAN', 'CF-GAMMA-MEAN',
              'CF-GAMMA-REL', 'CF-RAND-REL', 'O-MATCHED-BASE')
STRATA = ('LOW_SYNERGY', 'HIGH_SYNERGY')


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def digest(x):
    return hashlib.sha256(dump(x).encode()).hexdigest()


def filehash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines() if line.strip()]


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with Path(path).open('x', encoding='utf-8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)


def table(path, rows):
    if not rows:
        return
    with Path(path).open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def load_r0_manifest():
    manifest = json.loads((R0_ROOT / 'RUN_MANIFEST.json').read_text(encoding='utf-8'))
    report = R0_ROOT / manifest.get('report', 'R0_REPORT.md')
    return manifest, report


def relation_feature(q_base, q_causal, p_base, p_causal, actions):
    delta_q = {a: float(q_causal[a]) - float(q_base[a]) for a in actions}
    delta_p = {a: float(p_causal.get(a, 0.0)) - float(p_base.get(a, 0.0)) for a in actions}
    spread = max(delta_q.values()) - min(delta_q.values())
    if spread <= 1e-12:
        return 0.5, 'NO_REL_SIGNAL', spread
    value = 0.5 + sum(delta_p[a] * delta_q[a] for a in actions) / (2.0 * spread)
    return max(0.0, min(1.0, value)), 'REL_SIGNAL', spread


def audit_r0(run):
    """Pure offline audit, with deterministic R0 reconstruction for occupancy."""
    manifest, report = load_r0_manifest()
    required = ['candidate_relations.jsonl', 'selected_panels.jsonl', 'raw_response_matrix.jsonl',
                'prediction_results.csv', 'outcome_audit.jsonl', 'post_label_diagnostics.jsonl']
    missing = [name for name in required if not (R0_CONFIRM / name).exists()]
    root_report_missing = not (PROJECT / 'R0_REPORT.md').exists()
    if missing:
        raise RuntimeError('R1_AUDIT_BLOCKED: missing R0 artifacts: ' + ','.join(missing))
    candidates = read_jsonl(R0_CONFIRM / 'candidate_relations.jsonl')
    panels = read_jsonl(R0_CONFIRM / 'selected_panels.jsonl')
    raw_responses = read_jsonl(R0_CONFIRM / 'raw_response_matrix.jsonl')
    outcomes = read_jsonl(R0_CONFIRM / 'outcome_audit.jsonl')
    posthoc = read_jsonl(R0_CONFIRM / 'post_label_diagnostics.jsonl')
    by_id = {row['parent_id']: row for row in candidates}
    response_index = {(r['batch_id'], r['policy_id'], r['state_id']): r for r in raw_responses}
    y_by_batch_policy = {(r['batch_id'], r['policy_id']): r['Y'] for r in outcomes}
    plist = r0.policy_library()
    policy_by_id = {p.id: p for p in plist}
    audit_rows, reconstruct = [], []
    for batch in sorted({p['batch_id'] for p in panels}):
        batch_number = int(batch.split('b')[-1])
        env = r0.Environment('confirm', batch_number)
        responder = r0.Responder(env)
        reconstructed, _, _ = r0.construct_pool(env, responder, 'confirm', batch_number)
        rec_by_id = {c.id: c for c in reconstructed}
        reconstruct.append({'batch_id': batch, 'raw_candidate_count': sum(1 for x in candidates if x['batch_id'] == batch),
                            'reconstructed_candidate_count': len(rec_by_id),
                            'candidate_ids_match': {x['parent_id'] for x in candidates if x['batch_id'] == batch} == set(rec_by_id)})
        evals = {p.id: r0.evaluate_policy(env, responder, p) for p in plist}
        for panel in [x for x in panels if x['batch_id'] == batch]:
            selected = [by_id[cid] for cid in panel['panel']]
            train_ids = panel['train_policy_ids']
            stage_values = [by_id[cid]['base']['t'] for cid in panel['panel']]
            kappas = [by_id[cid]['base']['kappa'] for cid in panel['panel']]
            betas = [by_id[cid]['base']['beta'] for cid in panel['panel']]
            gammas = [by_id[cid]['gamma'] for cid in panel['panel']]
            qdisp, train_visit, post_visit = [], [], []
            for cand in selected:
                base_id, causal_id = cand['state_ids']
                train_quality = []
                for pid in train_ids:
                    rb = response_index[(batch, pid, base_id)]['quality']
                    rc = response_index[(batch, pid, causal_id)]['quality'] if panel['method'].startswith('CF') else rb
                    train_quality.append((rb + rc) / 2.0 if panel['method'].startswith('CF') else rb)
                qdisp.append(float(np.var(train_quality)))
                rec = rec_by_id.get(cand['parent_id'])
                if rec is not None:
                    train_visit.append(float(np.mean([(evals[pid][1].get(rec.base, 0.0) + evals[pid][1].get(rec.causal, 0.0)) / 2.0 for pid in train_ids])))
                    post_visit.append(float(np.mean([(evals[pid][1].get(rec.base, 0.0) + evals[pid][1].get(rec.causal, 0.0)) / 2.0 for pid in policy_by_id])))
            audit_rows.append({
                'batch_id': batch, 'fold': panel['fold'], 'method': panel['method'], 'budget': panel['budget'],
                'unique_parents': len(selected), 'state_response_budget': panel['logical_response_calls'],
                'unique_state_ids': len(set(x for c in selected for x in c['state_ids'] if panel['method'].startswith('CF') or x == c['state_ids'][0])),
                'stage_counts': json.dumps(dict(Counter(stage_values)), sort_keys=True),
                'kappa_counts': json.dumps(dict(Counter(kappas)), sort_keys=True),
                'beta_counts': json.dumps(dict(Counter(betas)), sort_keys=True),
                'gamma_mean': float(np.mean(gammas)) if gammas else None,
                'gamma_max': float(max(gammas)) if gammas else None,
                'train_occupancy_mean': float(np.mean(train_visit)) if train_visit else None,
                'posthoc_occupancy_mean': float(np.mean(post_visit)) if post_visit else None,
                'train_policy_quality_variance': float(np.mean(qdisp)) if qdisp else None,
            })
    table(run / 'AUDIT_FINDINGS.csv', audit_rows)
    table(run / 'R0_RECONSTRUCTION_CHECK.csv', reconstruct)
    groups = defaultdict(list)
    for row in outcomes:
        groups[row['group']].append(float(row['Y']))
    group_summary = [{'group': g, 'n_rows': len(v), 'Y_min': min(v), 'Y_max': max(v), 'Y_mean': statistics.mean(v)} for g, v in sorted(groups.items())]
    report = [
        '# R0 measurement audit', '',
        f'- R0 run: `{R0_ROOT}`',
        f'- R0 report root path exists: `{not root_report_missing}`; manifest-resolved report: `{report}`',
        f'- required artifact missing: `{missing}`',
        f'- raw candidate rows: `{len(candidates)}`; selected panel rows: `{len(panels)}`; raw policy-state rows: `{len(raw_responses)}`',
        '', '## Findings',
        '- Ordinary panels use one base state per selected parent; CF panels use both state IDs. The 12/24 budgets therefore expose 12/24 ordinary parents versus 6/12 CF parents.',
        '- CF selection records the two branch IDs but the R0 feature is the mean of branch qualities. No action-probability change feature is present in the R0 panel/prediction artifacts.',
        '- Occupancy and stage/kappa/beta coverage were reconstructed from the exact R0 evaluator for audit only. They were not fed back into R0 or R1 selectors.',
        '- Group Y variation is reported below; the five leave-one-group-out folds are not five independent model families.',
        '', '## Y by conservative group', '', '| group | rows | Y min | Y max | Y mean |', '|---|---:|---:|---:|---:|',
    ]
    report += [f"| {x['group']} | {x['n_rows']} | {x['Y_min']:.6f} | {x['Y_max']:.6f} | {x['Y_mean']:.6f} |" for x in group_summary]
    report += ['', '## Audit status', '', '`R0_MEASUREMENT_AUDIT_COMPLETE`; reconstruction match and coverage tables are saved separately. The audit is diagnostic and does not alter R0 scores.']
    (run / 'R0_MEASUREMENT_AUDIT.md').write_text('\n'.join(report), encoding='utf-8')
    return {'candidates': len(candidates), 'panels': len(panels), 'responses': len(raw_responses), 'reconstruction': reconstruct,
            'group_summary': group_summary, 'root_report_missing': root_report_missing}


def relation_audit(run):
    candidates = {x['parent_id']: x for x in read_jsonl(R0_CONFIRM / 'candidate_relations.jsonl')}
    panels = read_jsonl(R0_CONFIRM / 'selected_panels.jsonl')
    responses = read_jsonl(R0_CONFIRM / 'raw_response_matrix.jsonl')
    response = {(r['batch_id'], r['policy_id'], r['state_id']): r for r in responses}
    result_rows, summary = [], []
    for panel in panels:
        if panel['method'] not in ('CF-GAMMA', 'CF-RAND'):
            continue
        feats = defaultdict(list)
        states = defaultdict(list)
        for cid in panel['panel']:
            c = candidates[cid]
            actions = c['actions']; qb = dict(zip(actions, c['q_base'])); qc = dict(zip(actions, c['q_causal']))
            for pid in panel['train_policy_ids'] + panel['test_policy_ids']:
                pb = {a: v for a, v in response[(panel['batch_id'], pid, c['state_ids'][0])]['probabilities']}
                pc = {a: v for a, v in response[(panel['batch_id'], pid, c['state_ids'][1])]['probabilities']}
                value, status, spread = relation_feature(qb, qc, pb, pc, actions)
                feats[pid].append(value); states[pid].append(status)
                result_rows.append({'batch_id': panel['batch_id'], 'fold': panel['fold'], 'method': panel['method'], 'budget': panel['budget'],
                                    'policy_id': pid, 'candidate_id': cid, 'S_rel': value, 'status': status, 'delta_q_spread': spread})
        # Fit the same one-feature ridge separately for each panel, then score held-out policies.
        y_rows = read_jsonl(R0_CONFIRM / 'outcome_audit.jsonl')
        y = {(r['batch_id'], r['policy_id']): r['Y'] for r in y_rows}
        train_groups = panel['train_policy_ids']; test_groups = panel['test_policy_ids']
        train_x = [float(np.mean(feats[pid])) for pid in train_groups]; train_y = [y[(panel['batch_id'], pid)] for pid in train_groups]
        model = r0.fit_ridge(train_x, train_y, [pid.split('-')[0] for pid in train_groups])
        errors = []
        for pid in test_groups:
            _, pred = r0.predict(model, float(np.mean(feats[pid])))
            errors.append(abs(pred - y[(panel['batch_id'], pid)]))
        summary.append({'batch_id': panel['batch_id'], 'fold': panel['fold'], 'method': panel['method'], 'budget': panel['budget'],
                        'test_MAE_REL': float(np.mean(errors)), 'no_rel_fraction_test': float(np.mean([all(s == 'NO_REL_SIGNAL' for s in states[pid]) for pid in test_groups])),
                        'pair_count': len(panel['panel'])})
    table(run / 'r1_relational_predictions.csv', result_rows)
    table(run / 'r1_relational_summary.csv', summary)
    checks = {
        'common_shift_invariance': relation_feature({'a': 1., 'b': .5}, {'a': 2., 'b': 1.5}, {'a': 1., 'b': 0.}, {'a': .5, 'b': .5}, ('a', 'b'))[0] == .5,
        'unchanged_action_distribution_is_half': relation_feature({'a': 1., 'b': .5}, {'a': 1.2, 'b': .5}, {'a': .5, 'b': .5}, {'a': .5, 'b': .5}, ('a', 'b'))[0] == .5,
        'all_values_in_unit_interval': all(0.0 <= float(r['S_rel']) <= 1.0 for r in result_rows),
        'rows': len(result_rows), 'panels': len(summary),
    }
    save(run / 'r1_relational_feature_checks.json', checks)
    return summary, checks


# ---------------------------------------------------------------------------
# R1 mechanism-strength sensitivity experiment
# ---------------------------------------------------------------------------

class R1Environment(r0.Environment):
    """The R0 three-stage simulator with only kappa stratified.

    Catalog generation, transitions, reward calculation, policies and exact
    oracle are inherited unchanged.  The independent RNG draw below chooses
    kappa from the pre-registered stratum; beta and all catalogs are still
    generated by the inherited environment seed.
    """
    def __init__(self, phase, batch, stratum):
        import random
        rng = random.Random(r0.seed('r1-stratum', phase, batch))
        choices = (0, 4) if stratum == 'LOW_SYNERGY' else (8, 12)
        self.r1_stratum = stratum
        self.r1_kappa = rng.choice(choices)
        super().__init__(phase, batch, kappa=self.r1_kappa)


def _r1_stratum(phase, batch):
    if phase == 'dev':
        return ('LOW_SYNERGY', 'HIGH_SYNERGY', 'LOW_SYNERGY', 'HIGH_SYNERGY', 'LOW_SYNERGY')[batch]
    return 'LOW_SYNERGY' if batch < 10 else 'HIGH_SYNERGY'


def _candidate_row(batch_id, env, c):
    return {'batch_id': batch_id, 'parent_id': c.id,
            'base': env.public(c.base), 'causal': env.public(c.causal),
            'state_ids': c.state_ids, 'actions': c.actions,
            'q_base': c.q_base, 'q_causal': c.q_causal, 'gamma': c.gamma,
            'D': [((c.q_causal[i]-c.q_causal[j])-(c.q_base[i]-c.q_base[j]))
                  for i in range(len(c.actions)) for j in range(i+1, len(c.actions))],
            'category': 'STRONG_CONTRAST' if c.gamma > r0.GAMMA else 'OTHER_RETAINED',
            'reference': 'EXACT_PUBLIC', 'source_probability': c.source_probability,
            'reachability': 'both branches in complete reachable support'}


def _rel_panel_average(panel, pid, candidates, response_index):
    vals = []
    for c in panel:
        actions = c.actions
        qb = dict(zip(actions, c.q_base)); qc = dict(zip(actions, c.q_causal))
        rb = response_index[(c._batch_id, pid, c.state_ids[0])]
        rc = response_index[(c._batch_id, pid, c.state_ids[1])]
        pb = dict(rb['probabilities']); pc = dict(rc['probabilities'])
        vals.append(relation_feature(qb, qc, pb, pc, actions)[0])
    return float(np.mean(vals)) if vals else 0.0


def _panel_for_method(method, candidates, training, budget, panel_seed):
    """Map R1 names to the unchanged R0 panel selector."""
    if method == 'O-MATCHED-BASE':
        return r0.select_panel('CF-GAMMA', candidates, training, budget, panel_seed)
    base = method.replace('-MEAN', '').replace('-REL', '')
    return r0.select_panel(base, candidates, training, budget, panel_seed)


def _feature_r1(method, panel, pid, training, candidates, response_index):
    if method == 'TRAIN-MEAN':
        return 0.0
    if method in ('CF-GAMMA-REL', 'CF-RAND-REL'):
        return _rel_panel_average(panel, pid, candidates, response_index)
    paired = method.startswith('CF-')
    if method == 'O-MATCHED-BASE':
        paired = False
    return r0.panel_average(panel, training.responses, pid, paired)


def _tag_candidates(candidates, batch_id):
    # Candidate is frozen dataclass; attach batch provenance without changing
    # R0 objects by using a tiny proxy with the same public fields.
    for c in candidates:
        object.__setattr__(c, '_batch_id', batch_id)


def _bootstrap_mean(values, indices):
    arr = np.asarray(values, dtype=float)
    samples = arr[indices].mean(axis=1)
    return float(np.quantile(samples, .025)), float(np.quantile(samples, .975))


def _write_jsonl(path, rows):
    with path.open('w', encoding='utf-8') as f:
        for row in rows:
            f.write(dump(row) + '\n')
        f.flush(); os.fsync(f.fileno())


def execute_r1(run, phase):
    manifest = json.loads((run / 'RUN_MANIFEST.json').read_text(encoding='utf-8'))
    assert manifest['source_hash'] == filehash(Path(__file__)), 'Source changed after freeze; create a new run'
    config = json.loads((run / 'r1_protocol_lock.json').read_text(encoding='utf-8'))
    assert filehash(run / 'r1_protocol_lock.json') == manifest['protocol_hash']
    if phase == 'confirm':
        assert (run / 'dev' / 'COMPLETE.json').exists(), 'dev phase must complete first'
        assert (run / 'TEST_RESULTS.json').exists(), 'pytest gate missing'
    out = run / phase
    out.mkdir(exist_ok=False)
    started = time.perf_counter()
    count = config['dev_batches'] if phase == 'dev' else config['confirm_batches']
    jsonl_names = ('task_definitions', 'candidate_relations', 'selected_panels', 'predictions_before_labels',
                   'raw_response_matrix', 'outcome_audit', 'candidate_attempts',
                   'split_provenance', 'post_label_diagnostics')
    handles = {n: (out / (n + '.jsonl')).open('x', encoding='utf-8') for n in jsonl_names}
    def emit(name, row):
        handles[name].write(dump(row) + '\n')
    all_predictions, scored, metrics, coverage = [], [], [], []
    completed = 0
    try:
        for batch in range(count):
            if time.perf_counter() - started >= config['wall_limit_seconds']:
                break
            stratum = _r1_stratum(phase, batch)
            env = R1Environment('r1_' + phase + '_' + stratum.lower(), batch, stratum)
            batch_id = env.task_id
            responder = r0.Responder(env)
            plist = r0.policy_library()
            emit('task_definitions', {'batch_id': batch_id, 'stratum': stratum, **env.manifest()})
            candidates, attempts, nstates = r0.construct_pool(env, responder, 'r1_' + phase + '_' + stratum.lower(), batch)
            if len(candidates) < config['candidate_target'] // 2:
                raise RuntimeError(f'{batch_id}: candidate pool too small: {len(candidates)}')
            _tag_candidates(candidates, batch_id)
            for a in attempts:
                emit('candidate_attempts', {'batch_id': batch_id, 'stratum': stratum, **a})
            for c in candidates:
                emit('candidate_relations', {'stratum': stratum, **_candidate_row(batch_id, env, c)})
            responses, raw = r0.response_matrix(env, responder, plist, candidates)
            response_index = {}
            for row in raw:
                emit('raw_response_matrix', {'stratum': stratum, **row})
                response_index[(batch_id, row['policy_id'], row['state_id'])] = row
            evaluations = {}
            def evaluator(p):
                if p.id not in evaluations:
                    evaluations[p.id] = r0.evaluate_policy(env, responder, p)
                return evaluations[p.id]
            prediction_rows = []
            panel_rows = []
            groups = sorted({p.group for p in plist})
            for held in groups:
                training = r0.training_view(plist, held, responses, evaluator, candidates)
                test = [p for p in plist if p.group == held]
                for budget in config['budgets']:
                    for method in config['methods']:
                        family = method.replace('-MEAN', '').replace('-REL', '')
                        panel_seed = r0.seed('r1-panel', batch_id, held, family, budget)
                        panel = _panel_for_method(method, candidates, training, budget, panel_seed)
                        fitted_x = [_feature_r1(method, panel, pid, training, candidates, response_index)
                                     for pid in training.policy_ids]
                        fitted = r0.fit_ridge(fitted_x, training.outcomes, list(training.groups))
                        logical_calls = (len(panel) if method == 'O-MATCHED-BASE' else budget) if panel else 0
                        prow = {'batch_id': batch_id, 'stratum': stratum, 'fold': held,
                                'budget': budget, 'method': method,
                                'logical_response_calls': logical_calls,
                                'panel': [c.id for c in panel],
                                'panel_hash': digest([c.id for c in panel]),
                                'train_policy_ids': list(training.policy_ids),
                                'test_policy_ids': [p.id for p in test],
                                'training_view_hash': digest({'policy_ids': training.policy_ids,
                                    'groups': training.groups, 'outcomes': training.outcomes,
                                    'responses': training.responses}),
                                'fitted': fitted,
                                'selection_source': 'training_fold_only',
                                'relation_feature': method.endswith('-REL')}
                        emit('selected_panels', prow); panel_rows.append(prow)
                        # Test features may read only the already-computed response
                        # matrix; they do not read test outcomes or occupancy.
                        test_view = r0.TrainingView(training.policy_ids, training.groups,
                                                    responses, training.outcomes,
                                                    training.occupancy_weights)
                        for p in test:
                            x = _feature_r1(method, panel, p.id, test_view, candidates, response_index)
                            raw_pred, pred = r0.predict(fitted, x)
                            row = {'batch_id': batch_id, 'stratum': stratum, 'fold': held,
                                   'budget': budget, 'method': method, 'policy_id': p.id,
                                   'feature': x, 'prediction_raw': raw_pred, 'prediction': pred,
                                   'panel_hash': prow['panel_hash'],
                                   'training_view_hash': prow['training_view_hash'],
                                   'source': 'R1_REAL_SYNTHETIC_ENV', 'fixture': False}
                            emit('predictions_before_labels', row); prediction_rows.append(row)
            # Durable prediction gate before labels become available.
            handles['predictions_before_labels'].flush(); os.fsync(handles['predictions_before_labels'].fileno())
            pred_hash = filehash(out / 'predictions_before_labels.jsonl')
            external = {p.id: evaluator(p)[0] for p in plist}
            for row in prediction_rows:
                scored_row = {**row, 'Y': external[row['policy_id']],
                              'abs_error': abs(row['prediction'] - external[row['policy_id']]),
                              'label_unlock_hash': pred_hash}
                scored.append(scored_row)
            # fold-level metrics (responses and repeats are not independent here)
            bykey = defaultdict(list)
            for row in scored[-len(prediction_rows):]:
                bykey[(row['stratum'], row['batch_id'], row['fold'], row['budget'], row['method'])].append(row)
            for key, rows in bykey.items():
                stratum_k, bid, fold, budget, method = key
                metrics.append({'stratum': stratum_k, 'batch_id': bid, 'fold': fold,
                                'budget': budget, 'method': method, 'MAE': float(np.mean([r['abs_error'] for r in rows])),
                                'test_policies': len(rows)})
            for p in plist:
                ev = evaluator(p)
                emit('outcome_audit', {'batch_id': batch_id, 'stratum': stratum, 'policy_id': p.id,
                                       'group': p.group, **ev[2], 'prediction_file_hash_at_unlock': pred_hash})
            for prow in panel_rows:
                chosen = [next(c for c in candidates if c.id == cid) for cid in prow['panel']]
                fold_training = r0.training_view(plist, prow['fold'], responses, evaluator, candidates)
                fold_training = r0.TrainingView(fold_training.policy_ids, fold_training.groups,
                                                responses, fold_training.outcomes,
                                                fold_training.occupancy_weights)
                vectors = [[_feature_r1(prow['method'], chosen, p.id, fold_training, candidates, response_index)
                            for p in [x for x in plist if x.group == prow['fold']]]]
                emit('post_label_diagnostics', {'batch_id': batch_id, 'stratum': stratum,
                    'fold': prow['fold'], 'method': prow['method'], 'budget': prow['budget'],
                    'mean_Gamma': float(np.mean([c.gamma for c in chosen])) if chosen else None,
                    'panel_count': len(chosen), 'test_local_feature_variance': float(np.var(vectors[0])) if vectors and vectors[0] else None})
            coverage.append({'stratum': stratum, 'batch_id': batch_id, 'kappa': env.kappa, 'beta': env.beta,
                             'candidate_count': len(candidates), 'strong_count': sum(c.gamma > r0.GAMMA for c in candidates),
                             'gamma_mean': float(np.mean([c.gamma for c in candidates])),
                             'gamma_max': float(max(c.gamma for c in candidates)), 'reachable_states': nstates,
                             'parents_attempted': len(attempts),
                             'parent_eligibility_rule': 'same t/held/catalog reachable money delta with identical canonical legal action set'})
            completed += 1
            for f in handles.values(): f.flush()
            print(f'{phase} batch {completed}/{count}: stratum={stratum} kappa={env.kappa} parents={len(candidates)} wall={time.perf_counter()-started:.1f}s', flush=True)
    finally:
        for f in handles.values(): f.close()
    table(out / 'prediction_results.csv', scored)
    table(out / 'metrics_by_batch_fold_budget.csv', metrics)
    table(out / 'coverage_support.csv', coverage)
    # Compact method summary and paired differences use bootstrap over batches,
    # with identical indices for every method within a stratum/budget.
    method_summary, pair_rows = _summarize_r1(metrics, config)
    table(out / 'method_summary.csv', method_summary)
    table(out / 'paired_differences.csv', pair_rows)
    save(out / 'cost_summary.json', {'phase': phase, 'completed_batches': completed,
          'candidate_count_total': int(sum(x['candidate_count'] for x in coverage)),
          'logical_budget_per_system': config['budgets'], 'model_calls': 0, 'new_balatro_runs': 0,
          'wall_seconds': time.perf_counter() - started})
    save(out / 'COMPLETE.json', {'status': 'COMPLETE' if completed == count else 'PARTIAL_TIMEOUT',
                                 'completed': completed, 'planned': count,
                                 'wall_seconds': time.perf_counter() - started})
    return {'completed': completed, 'metrics': metrics, 'coverage': coverage}


def _summarize_r1(metrics, config):
    by_batch = defaultdict(list)
    for r in metrics:
        by_batch[(r['stratum'], r['batch_id'], r['method'], int(r['budget']))].append(float(r['MAE']))
    means = {k: float(np.mean(v)) for k, v in by_batch.items()}
    strata = list(STRATA) + ['ALL']
    summary, diffs = [], []
    rng = np.random.default_rng(r0.seed('r1-bootstrap'))
    for stratum in strata:
        bids = sorted({b for s, b, m, bu in means if stratum == 'ALL' or s == stratum})
        if not bids:
            continue
        indices = rng.integers(0, len(bids), size=(10000, len(bids)))
        for budget in config['budgets']:
            vals = {}
            for method in config['methods']:
                arr = np.array([means[(s, b, method, int(budget))]
                                for b in bids for s in ([stratum] if stratum != 'ALL' else STRATA)
                                if (s, b, method, int(budget)) in means], dtype=float)
                if len(arr) != len(bids):
                    # For ALL, combine both strata by batch id; IDs are unique.
                    continue
                vals[method] = arr
                lo, hi = _bootstrap_mean(arr, indices)
                summary.append({'stratum': stratum, 'method': method, 'budget': budget,
                                'MAE': float(arr.mean()), 'bootstrap_low': lo, 'bootstrap_high': hi,
                                'n_batches': len(arr)})
            comparisons = [('CF-GAMMA-REL','CF-GAMMA-MEAN'), ('CF-RAND-REL','CF-RAND-MEAN'),
                           ('CF-GAMMA-MEAN','O-RAND'), ('CF-GAMMA-MEAN','CF-RAND-MEAN'),
                           ('O-MATCHED-BASE','CF-GAMMA-MEAN')]
            for left, right in comparisons:
                if left not in vals or right not in vals: continue
                delta = vals[left] - vals[right]
                lo, hi = _bootstrap_mean(delta, indices)
                diffs.append({'stratum': stratum, 'budget': budget, 'method': left, 'baseline': right,
                              'delta_MAE': float(delta.mean()), 'bootstrap_low': lo, 'bootstrap_high': hi,
                              'wins': int((delta < -1e-12).sum()), 'ties': int((abs(delta) <= 1e-12).sum()),
                              'losses': int((delta > 1e-12).sum()), 'n_batches': len(delta)})
    return summary, diffs


def freeze_r1(run):
    run.mkdir(parents=True, exist_ok=False)
    _, r0_report = load_r0_manifest()
    lock = {'version': R1_VERSION, 'created_utc': time.time(),
            'r0_run': str(R0_ROOT), 'r0_report_resolved': str(r0_report),
            'r0_report_at_project_root': False,
            'dev_batches': 5, 'confirm_batches': 20, 'confirm_strata': {'LOW_SYNERGY': 10, 'HIGH_SYNERGY': 10},
            'candidate_target': 48, 'candidate_parent_limit': 240,
            'strata': {'LOW_SYNERGY': [0,4], 'HIGH_SYNERGY': [8,12]},
            'budgets': [12,24], 'methods': list(R1_METHODS),
            'environment_unchanged_from_r0': ['stages','catalogs','transitions','reward','policy_library','oracle','split','predictor','gamma_threshold'],
            'changed_only': 'kappa stratum selection; independent r1 phase seed namespace',
            'relation_feature': 'S_rel=0.5+sum_a Delta_p(a)*Delta_Q(a)/(2*R), R=max(Delta_Q)-min(Delta_Q); 0.5 if R≈0',
            'selection': 'all panel choices use training-fold responses/outcomes only; labels unlocked after predictions fsync',
            'split': 'leave-one-conservative-rule-group-out', 'model_calls': 0, 'new_balatro_runs': 0,
            'wall_limit_seconds': 1800, 'history_policy': 'R0 read-only'}
    save(run / 'r1_protocol_lock.json', lock)
    for name, target in [('EXPERIMENT_PLAN.md','EXPERIMENT_PLAN_SNAPSHOT.md'), ('CODEX_NEXT_RUN_R1.md','CODEX_NEXT_RUN_R1_SNAPSHOT.md'), ('AGENTS.md','AGENTS_SNAPSHOT.md')]:
        (run / target).write_bytes((PROJECT / name).read_bytes())
    (run / 'R0_REPORT_SNAPSHOT.md').write_bytes(r0_report.read_bytes())
    src = [Path(__file__), R0_CODE, PROJECT / 'benchmark/src/balatro_cf/c_pred_pipeline.py', r0_report]
    save(run / 'source_fingerprints.json', {str(p): filehash(p) for p in src})
    save(run / 'RUN_MANIFEST.json', {'run_id': run.name, 'status': 'PROTOCOL_FROZEN',
         'utc': time.time(), 'cwd': str(PROJECT), 'source_hash': filehash(Path(__file__)),
         'protocol_hash': filehash(run / 'r1_protocol_lock.json'), 'r0_read_only': True,
         'model_calls': 0, 'new_balatro_runs': 0})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--phase', choices=('freeze','audit','dev','confirm'), required=True)
    args = parser.parse_args(); run = args.run.resolve()
    if args.phase == 'freeze':
        freeze_r1(run)
    elif args.phase == 'audit':
        audit = audit_r0(run); rel = relation_audit(run)
        save(run / 'AUDIT_RUN_MANIFEST.json', {'status': 'AUDIT_COMPLETE', 'audit': audit,
             'relation_checks': rel[1], 'r0_read_only': True})
    else:
        execute_r1(run, args.phase)


if __name__ == '__main__':
    main()
