from collections import defaultdict

from balatro_cf.canonical import state_hash
from balatro_cf.data_access import load_cases


def test_sample_dataset_has_complete_counterfactual_triplets():
    cases = load_cases()
    assert len(cases) == 9
    variants = defaultdict(set)
    for case in cases:
        variants[case.pair_id].add(case.variant)
    assert len(variants) == 3
    assert set(map(frozenset, variants.values())) == {
        frozenset({"base", "causal", "control"})
    }


def test_control_changes_representation_not_canonical_state():
    cases = load_cases()
    by_pair = defaultdict(dict)
    for case in cases:
        by_pair[case.pair_id][case.variant] = case
    for variants in by_pair.values():
        assert state_hash(variants["base"].state_before) == state_hash(
            variants["control"].state_before
        )
        assert variants["base"].checkpoint_hash == variants["control"].checkpoint_hash


def test_fixtures_are_explicitly_not_game_measurements():
    assert all(
        case.provenance.get("not_a_game_measurement") is True
        for case in load_cases()
    )
