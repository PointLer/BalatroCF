import importlib.util
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location('r1_test_module', Path(__file__).with_name('r1_experiment.py'))
r1 = importlib.util.module_from_spec(SPEC)
sys.modules['r1_test_module'] = r1
assert SPEC and SPEC.loader
SPEC.loader.exec_module(r1)


def test_relation_feature_contract():
    # A common shift in all action values has no relational information.
    value, status, spread = r1.relation_feature(
        {'a': 1.0, 'b': 0.5}, {'a': 2.0, 'b': 1.5},
        {'a': 1.0, 'b': 0.0}, {'a': 0.5, 'b': 0.5}, ('a', 'b'))
    assert value == 0.5 and status == 'NO_REL_SIGNAL' and spread == 0.0
    # An unchanged policy distribution is also neutral.
    value, _, _ = r1.relation_feature(
        {'a': 1.0, 'b': 0.5}, {'a': 1.2, 'b': 0.5},
        {'a': 0.5, 'b': 0.5}, {'a': 0.5, 'b': 0.5}, ('a', 'b'))
    assert value == 0.5
    assert 0.0 <= value <= 1.0


def test_r0_artifact_resolution_and_root_report_discrepancy():
    manifest, report = r1.load_r0_manifest()
    assert Path(report).exists()
    assert not (ROOT / 'R0_REPORT.md').exists()
    assert manifest['status'].startswith('R0_COMPLETE')


def test_r1_method_budget_contract():
    assert 'CF-GAMMA-REL' in r1.R1_METHODS
    assert 'O-MATCHED-BASE' in r1.R1_METHODS
    assert r1.R1_METHODS.count('CF-GAMMA-MEAN') == 1
