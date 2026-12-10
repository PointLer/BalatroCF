from balatro_cf.data_access import load_cases
from balatro_cf.rollout import (
    ReferenceEvaluator,
    RolloutOutcome,
    confident_best,
    pair_is_primary_eligible,
)
from balatro_cf.schemas import action_key


class FakeBackend:
    def evaluate(self, case, action, *, rollout_index):
        del rollout_index
        key = action_key(action)
        best = max(case.reference_action_values, key=case.reference_action_values.get)
        if key == best:
            return RolloutOutcome(True, 0.9, 0.8)
        return RolloutOutcome(False, 0.2, 0.1)


def test_reference_evaluator_and_confidence_gate():
    base = next(case for case in load_cases() if case.case_id == "P001-base")
    evaluator = ReferenceEvaluator(FakeBackend(), continuations=20)
    estimates = evaluator.evaluate_case(base)
    best, reason = confident_best(estimates)
    assert best == "next_round:{}"
    assert reason == "confidence intervals separated"


def test_pair_filter_requires_a_reference_flip():
    cases = {case.case_id: case for case in load_cases()}
    evaluator = ReferenceEvaluator(FakeBackend(), continuations=20)
    eligible, reason = pair_is_primary_eligible(
        evaluator.evaluate_case(cases["P001-base"]),
        evaluator.evaluate_case(cases["P001-causal"]),
    )
    assert eligible is True
    assert "flips" in reason


def test_rollout_value_uses_preregistered_weights():
    outcome = RolloutOutcome(True, 0.5, 0.25)
    assert outcome.value == 0.825
