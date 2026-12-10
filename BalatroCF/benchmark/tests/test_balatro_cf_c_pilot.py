from pathlib import Path

from balatro_cf.c_pilot import audit_candidate_group
from balatro_cf.canonical import reverse_mapping_order, state_hash
from balatro_cf.schemas import ActionSpec, GameCase


def _case(tmp_path: Path, case_id: str, variant: str, money: int, parent: str, source: str = "live_balatrobot") -> GameCase:
    checkpoint = tmp_path / f"{case_id}.jkr"
    checkpoint.write_bytes(b"real-checkpoint-placeholder-for-provenance-test")
    state = {"state": "SHOP", "money": money, "shop": {"cards": []}}
    if variant == "control":
        state = reverse_mapping_order(state)
    return GameCase(
        case_id=case_id,
        pair_id="CP1-PAIR-01",
        variant=variant,
        checkpoint_hash=state_hash(state),
        seed="CP1-SEED-01",
        ante=2,
        round=4,
        state_before=state,
        legal_actions=[ActionSpec("next_round")],
        intervention_type="money_economic",
        intervention_delta={},
        reference_action_values={"next_round:{}": 0.5},
        expected_direction={"base": "baseline", "causal": "flip", "control": "invariant"}[variant],
        tags=["c_pilot_01"],
        split="exploratory",
        checkpoint_path=str(checkpoint),
        provenance={"source": source, "root_parent_id": parent},
    )


def test_candidate_gate_accepts_isolated_same_parent_triplet(tmp_path: Path):
    result = audit_candidate_group(
        _case(tmp_path, "CP1-BASE", "base", 7, "P1"),
        _case(tmp_path, "CP1-CAUSAL", "causal", 8, "P1"),
        _case(tmp_path, "CP1-CONTROL", "control", 7, "P1"),
        allowed_diff_fields=["money"],
        branch_execution_passed=True,
        reference_usable=True,
        control_prompt_bytes_differ=True,
        control_prompt_semantics_equal=True,
    )
    assert result.eligible


def test_candidate_gate_rejects_fixture_and_parent_leakage(tmp_path: Path):
    base = _case(tmp_path, "CP1-BASE", "base", 7, "P1", source="scripted_fixture")
    causal = _case(tmp_path, "CP1-CAUSAL", "causal", 8, "P2")
    control = _case(tmp_path, "CP1-CONTROL", "control", 7, "P1")
    base.provenance["not_a_game_measurement"] = True
    result = audit_candidate_group(
        base,
        causal,
        control,
        allowed_diff_fields=["money"],
        branch_execution_passed=True,
        reference_usable=True,
        control_prompt_bytes_differ=True,
        control_prompt_semantics_equal=True,
    )
    assert not result.eligible
    assert "NON_REAL_OR_FIXTURE_SOURCE" in result.reasons
    assert "SAME_PARENT_PROVENANCE_FAILED" in result.reasons


def test_failed_branch_can_never_be_eligible(tmp_path: Path):
    result = audit_candidate_group(
        _case(tmp_path, "CP1-BASE", "base", 7, "P1"),
        _case(tmp_path, "CP1-CAUSAL", "causal", 8, "P1"),
        _case(tmp_path, "CP1-CONTROL", "control", 7, "P1"),
        allowed_diff_fields=["money"],
        branch_execution_passed=False,
        reference_usable=True,
        control_prompt_bytes_differ=True,
        control_prompt_semantics_equal=True,
    )
    assert not result.eligible
    assert "BRANCH_EXECUTION_FAILED" in result.reasons

