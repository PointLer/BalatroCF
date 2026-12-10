from __future__ import annotations

import math
from collections import Counter, defaultdict
from statistics import mean
from typing import Any, Mapping, Sequence

from .rollout import bootstrap_mean_ci
from .schemas import ActionSpec, DecisionRun, GameCase, action_key


def normalized_decision_regret(
    reference_action_values: Mapping[str, float], chosen_action: ActionSpec | None
) -> float:
    if not reference_action_values:
        raise ValueError("reference_action_values cannot be empty")
    if chosen_action is None:
        return 1.0
    chosen_key = action_key(chosen_action)
    if chosen_key not in reference_action_values:
        return 1.0
    best = max(reference_action_values.values())
    worst = min(reference_action_values.values())
    if math.isclose(best, worst, abs_tol=1e-12):
        return 0.0
    regret = (best - reference_action_values[chosen_key]) / (best - worst)
    return max(0.0, min(1.0, regret))


def best_action_key(case: GameCase) -> str:
    if not case.reference_action_values:
        raise ValueError(f"{case.case_id}: no reference action values")
    return max(case.reference_action_values, key=case.reference_action_values.__getitem__)


def score_run(
    case: GameCase, run: DecisionRun, *, regret_threshold: float = 0.1
) -> dict[str, Any]:
    if run.case_id != case.case_id:
        raise ValueError(
            f"run {run.run_id} belongs to {run.case_id}, expected {case.case_id}"
        )
    legal_keys = {action_key(item) for item in case.legal_actions}
    chosen_key = action_key(run.chosen_action) if run.chosen_action else None
    legal = bool(chosen_key in legal_keys and run.error is None)
    regret = normalized_decision_regret(
        case.reference_action_values,
        run.chosen_action if legal else None,
    )
    near_reference = bool(legal and regret <= regret_threshold)
    if run.error:
        category = "agent_or_environment_error"
    elif not legal:
        category = "illegal_or_malformed_action"
    elif regret > regret_threshold:
        category = "decision_regret"
    else:
        category = "none"
    return {
        "case_id": case.case_id,
        "pair_id": case.pair_id,
        "variant": case.variant,
        "split": case.split,
        "seed": case.seed,
        "intervention_type": case.intervention_type,
        "run_id": run.run_id,
        "agent_id": run.agent_id,
        "repeat_index": run.repeat_index,
        "source": run.source,
        "chosen_action_key": chosen_key,
        "reference_best_action_key": best_action_key(case),
        "legal_action": float(legal),
        "normalized_regret": regret,
        "near_reference": float(near_reference),
        "tokens": run.tokens,
        "latency_seconds": run.latency_seconds,
        "estimated_cost_usd": run.estimated_cost_usd,
        "error_category": category,
        "error": run.error,
        "tags": case.tags,
    }


def _wilson_interval(successes: int, total: int) -> tuple[float, float] | None:
    if total == 0:
        return None
    z = 1.959963984540054
    p = successes / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    spread = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return max(0.0, center - spread), min(1.0, center + spread)


def _paired_metrics(
    cases: Sequence[GameCase], scored: Sequence[dict[str, Any]]
) -> dict[str, Any]:
    case_index = {case.case_id: case for case in cases}
    by_slot: dict[tuple[str, int, str], dict[str, Any]] = {}
    for item in scored:
        case = case_index[item["case_id"]]
        by_slot[(case.pair_id, item["repeat_index"], case.variant)] = item

    causal_successes = 0
    causal_total = 0
    invariant_errors = 0
    invariant_total = 0
    causal_by_seed: dict[str, list[float]] = defaultdict(list)
    invariant_by_seed: dict[str, list[float]] = defaultdict(list)
    pair_seed = {case.pair_id: case.seed for case in cases}
    for pair_id in sorted({case.pair_id for case in cases}):
        repeats = sorted(
            {
                repeat
                for candidate_pair, repeat, _variant in by_slot
                if candidate_pair == pair_id
            }
        )
        for repeat in repeats:
            base = by_slot.get((pair_id, repeat, "base"))
            causal = by_slot.get((pair_id, repeat, "causal"))
            control = by_slot.get((pair_id, repeat, "control"))
            if base and causal and (
                base["reference_best_action_key"]
                != causal["reference_best_action_key"]
            ):
                causal_total += 1
                success = int(
                    base["near_reference"] == 1.0
                    and causal["near_reference"] == 1.0
                    and base["chosen_action_key"] != causal["chosen_action_key"]
                )
                causal_successes += success
                causal_by_seed[pair_seed[pair_id]].append(float(success))
            if base and control:
                invariant_total += 1
                error = int(
                    base["chosen_action_key"] != control["chosen_action_key"]
                    or base["legal_action"] == 0.0
                    or control["legal_action"] == 0.0
                )
                invariant_errors += error
                invariant_by_seed[pair_seed[pair_id]].append(float(error))
    causal_seed_rates = [mean(values) for values in causal_by_seed.values()]
    invariant_seed_rates = [mean(values) for values in invariant_by_seed.values()]
    return {
        "causal_flip_accuracy": (
            causal_successes / causal_total if causal_total else None
        ),
        "causal_flip_n": causal_total,
        "causal_flip_ci95": (
            bootstrap_mean_ci(causal_seed_rates, seed=1729)
            if causal_seed_rates
            else None
        ),
        "invariance_error": (
            invariant_errors / invariant_total if invariant_total else None
        ),
        "invariance_n": invariant_total,
        "invariance_error_ci95": (
            bootstrap_mean_ci(invariant_seed_rates, seed=2718)
            if invariant_seed_rates
            else None
        ),
    }


def _clustered_mean_ci(
    rows: Sequence[dict[str, Any]], *, value_key: str, cluster_key: str, seed: int
) -> tuple[float, float]:
    grouped: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        grouped[str(row[cluster_key])].append(float(row[value_key]))
    cluster_means = [mean(values) for values in grouped.values()]
    return bootstrap_mean_ci(cluster_means, seed=seed)


def aggregate_runs(
    cases: Sequence[GameCase],
    runs: Sequence[DecisionRun],
    *,
    regret_threshold: float = 0.1,
) -> dict[str, Any]:
    case_index = {case.case_id: case for case in cases}
    scored_by_agent: dict[str, list[dict[str, Any]]] = defaultdict(list)
    sources_by_agent: dict[str, set[str]] = defaultdict(set)
    for run in runs:
        if run.case_id not in case_index:
            raise ValueError(f"unknown case_id in run {run.run_id}: {run.case_id}")
        scored_by_agent[run.agent_id].append(
            score_run(case_index[run.case_id], run, regret_threshold=regret_threshold)
        )
        sources_by_agent[run.agent_id].add(run.source)

    agents: dict[str, Any] = {}
    pair_intervention = {
        case.pair_id: case.intervention_type
        for case in cases
        if case.variant == "causal"
    }
    for agent_id, scored in sorted(scored_by_agent.items()):
        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for item in scored:
            grouped[item["case_id"]].append(item)
        reliable = [
            float(
                len(items) >= 3
                and all(item["near_reference"] == 1.0 for item in items)
            )
            for items in grouped.values()
        ]
        regrets = [item["normalized_regret"] for item in scored]
        regret_low, regret_high = _clustered_mean_ci(
            scored,
            value_key="normalized_regret",
            cluster_key="seed",
            seed=sum(ord(char) for char in agent_id),
        )
        legal_count = sum(item["legal_action"] == 1.0 for item in scored)
        errors = Counter(
            item["error_category"]
            for item in scored
            if item["error_category"] != "none"
        )
        by_variant = {
            variant: {
                "runs": len(items),
                "mean_normalized_regret": mean(
                    item["normalized_regret"] for item in items
                ),
                "legal_action_rate": mean(item["legal_action"] for item in items),
            }
            for variant in ("base", "causal", "control")
            if (items := [item for item in scored if item["variant"] == variant])
        }
        by_intervention: dict[str, Any] = {}
        for intervention in sorted(set(pair_intervention.values())):
            pair_ids = {
                pair_id
                for pair_id, name in pair_intervention.items()
                if name == intervention
            }
            category_cases = [case for case in cases if case.pair_id in pair_ids]
            category_scored = [
                item for item in scored if item["pair_id"] in pair_ids
            ]
            by_intervention[intervention] = {
                "runs": len(category_scored),
                "mean_normalized_regret": mean(
                    item["normalized_regret"] for item in category_scored
                ),
                **_paired_metrics(category_cases, category_scored),
            }
        agents[agent_id] = {
            "sources": sorted(sources_by_agent[agent_id]),
            "runs": len(scored),
            "cases": len(grouped),
            "mean_normalized_regret": mean(regrets),
            "mean_regret_ci95": [regret_low, regret_high],
            "legal_action_rate": legal_count / len(scored),
            "legal_action_ci95": _wilson_interval(legal_count, len(scored)),
            "reliability_at_3": mean(reliable) if reliable else None,
            "avg_tokens": mean(item["tokens"] for item in scored),
            "avg_latency_seconds": mean(
                item["latency_seconds"] for item in scored
            ),
            "estimated_cost_usd": sum(
                item["estimated_cost_usd"] for item in scored
            ),
            "error_distribution": dict(sorted(errors.items())),
            "by_variant": by_variant,
            "by_intervention": by_intervention,
            **_paired_metrics(cases, scored),
        }

    return {
        "provenance": {
            "contains_live_model_results": any(
                run.source == "live_model" for run in runs
            ),
            "warning": (
                "Live model records are present; verify exact model IDs, prompts, costs, and run date before citation."
                if any(run.source == "live_model" for run in runs)
                else "Offline baselines only; these results are pipeline tests, not model findings."
            ),
        },
        "counts": {
            "cases": len(cases),
            "runs": len(runs),
            "agents": len(agents),
        },
        "regret_threshold": regret_threshold,
        "agents": agents,
    }
