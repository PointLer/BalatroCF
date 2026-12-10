import csv
import json
from collections import defaultdict
from pathlib import Path

RUN = Path(__file__).resolve().parent
CONF = RUN / 'confirm'
metrics = list(csv.DictReader((CONF / 'metrics_by_batch_fold_budget.csv').open(encoding='utf-8')))
grouped = defaultdict(list)
for r in metrics:
    grouped[(r['method'], int(r['budget']))].append(r)
compression = []
for (method, budget), items in sorted(grouped.items()):
    comp = [float(r['compression_MAE']) for r in items if r['compression_MAE'] not in ('', 'None', None)]
    ext = [float(r['MAE']) for r in items]
    compression.append({'method': method, 'budget': budget, 'compression_MAE': sum(comp) / len(comp) if comp else None,
                        'external_Y_MAE': sum(ext) / len(ext), 'rows': len(ext)})
with (CONF / 'compression_summary.csv').open('w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(compression[0])); w.writeheader(); w.writerows(compression)
pred = [json.loads(x) for x in (CONF / 'predictions_before_labels.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
panels = [json.loads(x) for x in (CONF / 'selected_panels.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
checks = {
    'prediction_file_has_no_Y_before_unlock': all('Y' not in r and 'actual' not in r for r in pred),
    'selectors_exclude_heldout_group': all(all(not pid.startswith(p['fold'] + '-') for pid in p['train_policy_ids']) for p in panels),
    'selector_train_ids_nonempty': all(p['train_policy_ids'] for p in panels),
    'cf_and_ordinary_logical_budgets_equal': all((p['method'] == 'TRAIN-MEAN') or p['logical_response_calls'] == p['budget'] for p in panels),
    'no_fixture_marker_in_confirmation_predictions': all(not r.get('fixture', False) for r in pred),
    'prediction_rows': len(pred), 'panel_rows': len(panels),
}
(CONF / 'no_leakage_checks.json').write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'compression': compression, 'checks': checks}, ensure_ascii=False, indent=2))
