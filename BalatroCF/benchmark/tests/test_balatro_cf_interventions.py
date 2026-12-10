import pytest

from balatro_cf.canonical import diff_paths, state_hash
from balatro_cf.data_access import load_cases
from balatro_cf.interventions import (
    apply_state_intervention,
    assert_isolated_change,
    make_control_variant,
)


def test_single_path_intervention_is_auditable():
    base = next(case for case in load_cases() if case.case_id == "P001-base")
    changed, delta = apply_state_intervention(
        base.state_before, path="money", value=5
    )
    assert delta == {"path": "money", "before": 4, "after": 5}
    assert diff_paths(base.state_before, changed) == ["$.money"]
    assert_isolated_change(base.state_before, changed, {"money"})


def test_no_op_and_unexpected_interventions_fail():
    state = {"money": 5, "nested": {"hands": 4}}
    with pytest.raises(ValueError, match="does not change"):
        apply_state_intervention(state, path="money", value=5)
    with pytest.raises(ValueError, match="unexpected"):
        assert_isolated_change(state, {"money": 4, "nested": {"hands": 3}}, {"money"})


def test_control_variant_keeps_hash_and_reorders_actions():
    base = next(case for case in load_cases() if case.case_id == "P003-base")
    control = make_control_variant(base, case_id="P003-generated-control")
    assert state_hash(base.state_before) == state_hash(control.state_before)
    assert control.legal_actions == list(reversed(base.legal_actions))
    control.validate()
