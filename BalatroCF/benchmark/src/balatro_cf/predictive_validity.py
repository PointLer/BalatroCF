from __future__ import annotations

import json
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean
from typing import Any, Mapping, Sequence

from .scoring import score_run
from .schemas import DecisionRun, GameCase


@dataclass(frozen=True, slots=True)
class FullGameResult:
    agent_id: str
    seed: str
    ante_num: int
    round_num: int
    won: bool = False

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "FullGameResult":
        return cls(
            agent_id=str(data["agent_id"]),
            seed=str(data["seed"]),
            ante_num=int(data["ante_num"]),
            round_num=int(data["round_num"]),
            won=bool(data.get("won", False)),
        )

    @property
    def progress(self) -> float:
        return max(0.0, (self.ante_num - 1) * 3 + self.round_num)


def load_full_game_results(path: str | Path) -> list[FullGameResult]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("full-game results must be a JSON list")
    return [FullGameResult.from_dict(item) for item in data]


def _rank(values: Sequence[float]) -> list[float]:
    ordered = sorted(enumerate(values), key=lambda item: item[1])
    ranks = [0.0] * len(values)
    index = 0
    while index < len(ordered):
        end = index + 1
        while end < len(ordered) and ordered[end][1] == ordered[index][1]:
            end += 1
        average_rank = (index + 1 + end) / 2
        for position in range(index, end):
            ranks[ordered[position][0]] = average_rank
        index = end
    return ranks


def spearman_correlation(left: Sequence[float], right: Sequence[float]) -> float | None:
    if len(left) != len(right):
        raise ValueError("Spearman inputs must have equal length")
    if len(left) < 3:
        return None
    x = _rank(left)
    y = _rank(right)
    x_mean, y_mean = mean(x), mean(y)
    numerator = sum((a - x_mean) * (b - y_mean) for a, b in zip(x, y))
    denominator = math.sqrt(
        sum((a - x_mean) ** 2 for a in x)
        * sum((b - y_mean) ** 2 for b in y)
    )
    return numerator / denominator if denominator else None


def predictive_validity(
    cases: Sequence[GameCase],
    decision_runs: Sequence[DecisionRun],
    full_game_results: Sequence[FullGameResult],
) -> dict[str, Any]:
    case_index = {case.case_id: case for case in cases}
    regrets: dict[tuple[str, str], list[float]] = defaultdict(list)
    for run in decision_runs:
        case = case_index.get(run.case_id)
        if case is None:
            raise ValueError(f"unknown decision case: {run.case_id}")
        result = score_run(case, run)
        regrets[(run.agent_id, case.seed)].append(result["normalized_regret"])

    progress: dict[tuple[str, str], list[float]] = defaultdict(list)
    for item in full_game_results:
        progress[(item.agent_id, item.seed)].append(item.progress)

    keys = sorted(set(regrets) & set(progress))
    diagnostic_quality = [1.0 - mean(regrets[key]) for key in keys]
    run_progress = [mean(progress[key]) for key in keys]
    return {
        "paired_agent_seeds": len(keys),
        "spearman_rho": spearman_correlation(diagnostic_quality, run_progress),
        "pairs": [
            {
                "agent_id": agent_id,
                "seed": seed,
                "decision_quality": quality,
                "full_game_progress": outcome,
            }
            for (agent_id, seed), quality, outcome in zip(
                keys, diagnostic_quality, run_progress
            )
        ],
        "interpretation": (
            "Exploratory association only; it does not establish that the diagnostic metric causes full-game performance."
        ),
    }
