from balatro_cf.agents import RolloutReferenceAgent
from balatro_cf.data_access import load_cases
from balatro_cf.runner import run_agent
from balatro_cf.scoring import aggregate_runs, normalized_decision_regret
from balatro_cf.schemas import ActionSpec


def test_illegal_action_receives_maximum_regret():
    case = next(case for case in load_cases() if case.case_id == "P001-base")
    assert normalized_decision_regret(
        case.reference_action_values, ActionSpec("buy", {"card": 999})
    ) == 1.0


def test_reference_agent_perfectly_satisfies_fixture_metrics():
    cases = load_cases()
    runs = run_agent(cases, RolloutReferenceAgent(), repeats=3)
    summary = aggregate_runs(cases, runs)
    result = summary["agents"]["rollout_reference"]
    assert result["mean_normalized_regret"] == 0.0
    assert result["legal_action_rate"] == 1.0
    assert result["causal_flip_accuracy"] == 1.0
    assert result["invariance_error"] == 0.0
    assert result["reliability_at_3"] == 1.0
    assert summary["provenance"]["contains_live_model_results"] is False
