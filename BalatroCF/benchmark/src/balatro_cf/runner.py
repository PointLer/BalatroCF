from __future__ import annotations

import time
from dataclasses import replace
from typing import Sequence

from .agents import DecisionAgent
from .schemas import DecisionRun, GameCase
from .observations import OBSERVATION_SCHEMA_VERSION, agent_observation


def run_agent(
    cases: Sequence[GameCase],
    agent: DecisionAgent,
    *,
    repeats: int = 3,
) -> list[DecisionRun]:
    if repeats < 1:
        raise ValueError("repeats must be positive")
    records: list[DecisionRun] = []
    for case in cases:
        # Every agent type receives the same versioned view; the source case
        # remains intact for scoring and raw provenance.
        agent_case = replace(case, state_before=agent_observation(case.state_before))
        for repeat_index in range(repeats):
            started = time.perf_counter()
            try:
                decision = agent.choose_action(agent_case, repeat_index=repeat_index)
                error = decision.error
            except Exception as exc:  # preserve failures rather than losing a run
                from .agents import AgentDecision

                decision = AgentDecision(
                    None, "", error=f"{type(exc).__name__}: {exc}"
                )
                error = decision.error
            elapsed = time.perf_counter() - started
            model_config = dict(decision.metadata)
            model_config.setdefault("observation_schema_version", OBSERVATION_SCHEMA_VERSION)
            records.append(
                DecisionRun(
                    case_id=case.case_id,
                    run_id=f"{agent.agent_id}:{case.case_id}:r{repeat_index + 1}",
                    agent_id=agent.agent_id,
                    repeat_index=repeat_index,
                    source=agent.source,
                    chosen_action=decision.action,
                    raw_response=decision.raw_response,
                    tokens=decision.tokens,
                    latency_seconds=elapsed,
                    estimated_cost_usd=decision.estimated_cost_usd,
                    error=error,
                    model_config=model_config,
                )
            )
    return records


def run_agents(
    cases: Sequence[GameCase],
    agents: Sequence[DecisionAgent],
    *,
    repeats: int = 3,
) -> list[DecisionRun]:
    records: list[DecisionRun] = []
    for agent in agents:
        records.extend(run_agent(cases, agent, repeats=repeats))
    return records
