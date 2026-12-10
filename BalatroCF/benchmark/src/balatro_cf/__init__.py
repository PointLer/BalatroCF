"""Balatro-CF: decision-level counterfactual evaluation for Balatro agents."""

from .schemas import ActionSpec, DecisionRun, GameCase
from .scoring import aggregate_runs, normalized_decision_regret, score_run

__all__ = [
    "ActionSpec",
    "DecisionRun",
    "GameCase",
    "aggregate_runs",
    "normalized_decision_regret",
    "score_run",
]

__version__ = "0.1.0"
