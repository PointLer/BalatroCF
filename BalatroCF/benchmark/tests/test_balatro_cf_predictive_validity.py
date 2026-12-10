import pytest

from balatro_cf.agents import RolloutReferenceAgent
from balatro_cf.data_access import load_cases
from balatro_cf.predictive_validity import (
    FullGameResult,
    predictive_validity,
    spearman_correlation,
)
from balatro_cf.runner import run_agent


def test_spearman_handles_ties_and_monotonic_values():
    assert spearman_correlation([1, 2, 3], [10, 20, 30]) == pytest.approx(1.0)
    assert spearman_correlation([1, 1, 1], [10, 20, 30]) is None


def test_predictive_validity_joins_on_agent_and_seed():
    cases = load_cases()
    runs = run_agent(cases, RolloutReferenceAgent(), repeats=1)
    full = [
        FullGameResult("rollout_reference", seed, ante_num=index + 2, round_num=1)
        for index, seed in enumerate(sorted({case.seed for case in cases}))
    ]
    result = predictive_validity(cases, runs, full)
    assert result["paired_agent_seeds"] == 3
    # Decision quality is tied at 1.0, so a rank correlation is undefined.
    assert result["spearman_rho"] is None
