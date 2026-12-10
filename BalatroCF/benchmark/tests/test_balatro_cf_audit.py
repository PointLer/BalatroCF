from copy import deepcopy

from balatro_cf.audit import audit_dataset
from balatro_cf.data_access import load_cases


def test_sample_dataset_passes_leakage_and_triplet_audit():
    result = audit_dataset(load_cases())
    assert result["valid"] is True
    assert result["counts"]["pairs"] == 3
    assert result["errors"] == []


def test_audit_detects_seed_leakage():
    cases = deepcopy(load_cases())
    cases[0].split = "test"
    result = audit_dataset(cases)
    assert result["valid"] is False
    assert any("seed leakage" in item for item in result["errors"])
