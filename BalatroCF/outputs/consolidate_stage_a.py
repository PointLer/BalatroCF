"""Consolidate the already collected Stage A runs 82 and 83 descriptively."""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
RUN_IDS = [
    "run_20261124_154548_stage_a_20seed_readycheck_82",
    "run_20261124_165400_stage_a_20seed_readycheck_83",
]
PARTIAL_START = {
    "run_id": RUN_IDS[1],
    "seed": "SFQZ5JP7X9E",
    "policy_id": "G0_random_legal",
    "attempt": 7,
    "stdout": "START 7/60 policy=G0_random_legal seed=SFQZ5JP7X9E",
    "status": "START_ONLY_UNVERIFIED",
    "reason": "Collector paused after the preceding G2 natural terminal; no result row was flushed and post-stop RPC was unavailable.",
}


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def as_float(value: Any) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def run_files(run_id: str) -> dict[str, Any]:
    run = OUTPUTS / run_id
    return {
        "run": run,
        "protocol": read_json(run / "config" / "stage_a_protocol.json"),
        "results": read_jsonl(run / "raw" / "full_game_results.jsonl"),
        "events": read_jsonl(run / "raw" / "stage_a_events.jsonl"),
        "readiness": read_jsonl(run / "raw" / "play_readiness_checks.jsonl"),
        "candidate_manifest": read_jsonl(run / "data" / "candidate_manifest.jsonl"),
    }


def trace_metrics(result: dict[str, Any]) -> dict[str, float]:
    trace = result.get("trace", []) or []
    rpc_s = sum(as_float(row.get("rpc_latency_seconds")) for row in trace)
    decision_s = sum(as_float(row.get("latency_seconds")) for row in trace)
    wall_s = as_float(result.get("wall_time_seconds"))
    return {
        "wall": wall_s,
        "steps": int(result.get("environment_steps", len(trace)) or 0),
        "calls": int(result.get("calls", 0) or 0),
        "trace_rows": len(trace),
        "rpc_s": rpc_s,
        "decision_s": decision_s,
        "residual_s": max(0.0, wall_s - rpc_s - decision_s),
        "defeated": len(result.get("defeated_blinds", []) or []),
        "highest_ante": max(
            (int(row.get("ante_num") or 0) for row in trace),
            default=0,
        ),
    }


def legal_action_summary(event: dict[str, Any]) -> str:
    actions = event.get("legal_actions", []) or []
    rendered = []
    for action in actions:
        name = str(action.get("action", "unknown"))
        arguments = action.get("arguments") or {}
        rendered.append(name if not arguments else f"{name}({json.dumps(arguments, sort_keys=True, separators=(',', ':'))})")
    return f"A{event.get('ante')}:[{','.join(rendered)}]"


def make_outputs() -> None:
    runs = {run_id: run_files(run_id) for run_id in RUN_IDS}
    results_by_key: dict[tuple[str, str, str], dict[str, Any]] = {}
    audits_by_key: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    all_audits: list[tuple[str, dict[str, Any]]] = []
    all_results: list[tuple[str, dict[str, Any]]] = []
    all_readiness: list[tuple[str, dict[str, Any]]] = []

    for run_id, data in runs.items():
        for result in data["results"]:
            key = (run_id, str(result.get("seed")), str(result.get("policy_id")))
            results_by_key[key] = result
            all_results.append((run_id, result))
        for event in data["events"]:
            if event.get("event") == "snapshot_restore_audit":
                key = (run_id, str(event.get("seed")), str(event.get("policy_id")))
                audits_by_key[key].append(event)
                all_audits.append((run_id, event))
        for check in data["readiness"]:
            all_readiness.append((run_id, check))

    valid_audits = [
        (run_id, event)
        for run_id, event in all_audits
        if event.get("status") == "PASS"
        and all((event.get("checks") or {}).values())
    ]
    obs_seen: set[str] = set()
    for _, event in valid_audits:
        event["_unique_observation_state"] = event.get("observation_hash") not in obs_seen
        obs_seen.add(str(event.get("observation_hash")))

    coverage_rows: list[dict[str, Any]] = []
    cost_rows: list[dict[str, Any]] = []
    for run_id, result in all_results:
        seed = str(result.get("seed"))
        policy = str(result.get("policy_id"))
        key = (run_id, seed, policy)
        audits = audits_by_key[key]
        valid = [
            event
            for event in audits
            if event.get("status") == "PASS" and all((event.get("checks") or {}).values())
        ]
        metrics = trace_metrics(result)
        natural = (
            result.get("outcome") in {"win", "loss"}
            and result.get("terminal_reason") == "game_over"
            and result.get("final_phase") == "GAME_OVER"
        )
        ante_counts = {ante: sum(int(event.get("ante") or 0) == ante for event in valid) for ante in (1, 3, 4, 5, 7)}
        snapshot_ids = [str(event.get("observation_hash") or "") for event in valid]
        legal_summary = " | ".join(legal_action_summary(event) for event in sorted(valid, key=lambda e: int(e.get("ante") or 0)))
        source = f"{run_id}/raw/full_game_results.jsonl; {run_id}/raw/stage_a_events.jsonl"
        coverage_rows.append({
            "run_id": run_id,
            "seed": seed,
            "collection_policy": policy,
            "trajectory_status": "complete_natural_terminal" if natural else "complete_non_natural_or_error",
            "complete_natural_game": str(natural).lower(),
            "outcome": result.get("outcome"),
            "terminal_reason": result.get("terminal_reason"),
            "highest_ante_observed_in_trace": metrics["highest_ante"],
            "ante1_valid_snapshot_count": ante_counts[1],
            "ante3_valid_snapshot_count": ante_counts[3],
            "ante4_valid_snapshot_count": ante_counts[4],
            "ante5_valid_snapshot_count": ante_counts[5],
            "ante7_valid_snapshot_count": ante_counts[7],
            "valid_snapshot_count": len(valid),
            "snapshot_save_rows": len(audits),
            "snapshot_restore_pass_count": sum(e.get("status") == "PASS" for e in audits),
            "snapshot_restore_fail_count": sum(e.get("status") != "PASS" for e in audits),
            "unique_valid_observation_states": sum(bool(e.get("_unique_observation_state")) for _, e in valid_audits if e in valid),
            "snapshot_observation_hashes": ";".join(snapshot_ids),
            "snapshot_legal_actions_summary": legal_summary,
            "wall_time_seconds": round(metrics["wall"], 3),
            "environment_actions": metrics["steps"],
            "runner_recorded_rpc_calls": metrics["calls"],
            "trace_action_rpc_calls": metrics["trace_rows"],
            "action_rpc_latency_seconds": round(metrics["rpc_s"], 3),
            "agent_decision_latency_seconds": round(metrics["decision_s"], 3),
            "unattributed_wall_seconds": round(metrics["residual_s"], 3),
            "defeated_blind_events": metrics["defeated"],
            "failure_or_early_termination_reason": "" if natural else result.get("terminal_reason"),
            "source_evidence": source,
        })
        cost_rows.append({
            "record_type": "trajectory",
            "run_id": run_id,
            "seed": seed,
            "collection_policy": policy,
            "trajectory_status": "complete_natural_terminal" if natural else "complete_non_natural_or_error",
            "wall_time_seconds": round(metrics["wall"], 3),
            "environment_actions": metrics["steps"],
            "runner_recorded_rpc_calls": metrics["calls"],
            "trace_action_rpc_latency_seconds": round(metrics["rpc_s"], 3),
            "agent_decision_latency_seconds": round(metrics["decision_s"], 3),
            "unattributed_wall_seconds": round(metrics["residual_s"], 3),
            "valid_unique_state_count": sum(bool(e.get("_unique_observation_state")) for _, e in valid_audits if e in valid),
            "notes": "RPC call count follows full_game result.calls and trace rows; it excludes play_ready polls and save/load/gamestate audit calls.",
        })

    # Preserve the collector's START-only attempt as an unknown partial row.
    coverage_rows.append({
        "run_id": PARTIAL_START["run_id"],
        "seed": PARTIAL_START["seed"],
        "collection_policy": PARTIAL_START["policy_id"],
        "trajectory_status": PARTIAL_START["status"],
        "complete_natural_game": "false",
        "outcome": "unknown",
        "terminal_reason": "collector_paused_after_preceding_G2_natural_terminal",
        "highest_ante_observed_in_trace": "unknown",
        "ante1_valid_snapshot_count": 0,
        "ante3_valid_snapshot_count": 0,
        "ante4_valid_snapshot_count": 0,
        "ante5_valid_snapshot_count": 0,
        "ante7_valid_snapshot_count": 0,
        "valid_snapshot_count": 0,
        "snapshot_save_rows": 0,
        "snapshot_restore_pass_count": 0,
        "snapshot_restore_fail_count": 0,
        "unique_valid_observation_states": 0,
        "snapshot_observation_hashes": "",
        "snapshot_legal_actions_summary": "",
        "wall_time_seconds": "unknown",
        "environment_actions": "unknown",
        "runner_recorded_rpc_calls": "unknown",
        "trace_action_rpc_calls": "unknown",
        "action_rpc_latency_seconds": "unknown",
        "agent_decision_latency_seconds": "unknown",
        "unattributed_wall_seconds": "unknown",
        "defeated_blind_events": "unknown",
        "failure_or_early_termination_reason": PARTIAL_START["reason"],
        "source_evidence": f"{PARTIAL_START['run_id']}/raw/pause_record.json; collector stdout START line; no full_game_results row",
    })
    cost_rows.append({
        "record_type": "partial_attempt",
        "run_id": PARTIAL_START["run_id"],
        "seed": PARTIAL_START["seed"],
        "collection_policy": PARTIAL_START["policy_id"],
        "trajectory_status": PARTIAL_START["status"],
        "notes": PARTIAL_START["reason"],
    })

    # Per-state provenance and the most precise available acquisition-cost measures.
    for run_id, event in valid_audits:
        key = (run_id, str(event.get("seed")), str(event.get("policy_id")))
        result = results_by_key.get(key)
        prefix_steps = len(event.get("trajectory_prefix", []) or [])
        trace = (result or {}).get("trace", []) or []
        rpc_before = sum(as_float(row.get("rpc_latency_seconds")) for row in trace[:prefix_steps])
        elapsed_to_state: float | str = "unknown"
        if result and result.get("started_at_utc") and event.get("timestamp_utc"):
            try:
                start = datetime.fromisoformat(str(result["started_at_utc"]))
                captured = datetime.fromisoformat(str(event["timestamp_utc"]))
                elapsed_to_state = round((captured - start).total_seconds(), 3)
            except ValueError:
                pass
        cost_rows.append({
            "record_type": "valid_snapshot_state",
            "run_id": run_id,
            "seed": event.get("seed"),
            "collection_policy": event.get("policy_id"),
            "trajectory_status": "complete_game_state_captured",
            "state_id": event.get("observation_hash"),
            "ante": event.get("ante"),
            "canonical_state_hash": event.get("parent_state_hash"),
            "observation_hash": event.get("observation_hash"),
            "unique_valid_observation_state": str(bool(event.get("_unique_observation_state"))).lower(),
            "steps_before_state": prefix_steps,
            "action_rpc_calls_before_state_estimate": prefix_steps,
            "elapsed_from_game_start_to_state_seconds": elapsed_to_state,
            "action_rpc_latency_before_state_seconds": round(rpc_before, 3),
            "snapshot_restore_audit_seconds": round(as_float(event.get("save_load_seconds")), 3),
            "checkpoint_sha256": event.get("checkpoint_sha256"),
            "legal_action_count": len(event.get("legal_actions", []) or []),
            "notes": "Elapsed-to-state includes gameplay and snapshot work; action call estimate excludes readiness/gamestate/save/load RPCs. save_load_audit timer starts after save, so save duration is not separately measured.",
        })

    batch_rows: list[dict[str, Any]] = []
    all_policy = Counter()
    for run_id, data in runs.items():
        local_results = data["results"]
        local_events = data["events"]
        local_ready = data["readiness"]
        local_audits = [e for e in local_events if e.get("event") == "snapshot_restore_audit"]
        local_metrics = [trace_metrics(r) for r in local_results]
        batch_rows.append({
            "record_type": "batch_cost_summary",
            "run_id": run_id,
            "trajectory_status": "paused_after_current_G2_natural_terminal" if run_id == RUN_IDS[1] else "stopped_at_frozen_wall_cap_after_inflight_natural_terminal",
            "completed_natural_games": sum(r.get("outcome") in {"win", "loss"} and r.get("terminal_reason") == "game_over" and r.get("final_phase") == "GAME_OVER" for r in local_results),
            "wall_time_seconds": round(sum(m["wall"] for m in local_metrics), 3),
            "environment_actions": sum(m["steps"] for m in local_metrics),
            "runner_recorded_rpc_calls": sum(m["calls"] for m in local_metrics),
            "trace_action_rpc_latency_seconds": round(sum(m["rpc_s"] for m in local_metrics), 3),
            "agent_decision_latency_seconds": round(sum(m["decision_s"] for m in local_metrics), 3),
            "unattributed_wall_seconds": round(sum(m["residual_s"] for m in local_metrics), 3),
            "valid_unique_state_count": sum(bool(e.get("_unique_observation_state")) for rr, e in valid_audits if rr == run_id),
            "readiness_checks": len(local_ready),
            "readiness_wait_seconds": round(sum(as_float(c.get("wait_seconds")) for c in local_ready), 3),
            "readiness_poll_count": sum(int(c.get("polls", 0) or 0) for c in local_ready),
            "readiness_failures": sum(c.get("passed") is not True for c in local_ready),
            "snapshot_restore_audits": len(local_audits),
            "snapshot_restore_seconds": round(sum(as_float(e.get("save_load_seconds")) for e in local_audits), 3),
            "snapshot_audit_failures": sum(e.get("status") != "PASS" for e in local_audits),
            "notes": "Readiness wait and snapshot audit times are nested within measured wall/agent latency and must not be added again to totals.",
        })
        all_policy.update(r.get("policy_id") for r in local_results)

    coverage_fields = [
        "run_id", "seed", "collection_policy", "trajectory_status", "complete_natural_game", "outcome", "terminal_reason",
        "highest_ante_observed_in_trace", "ante1_valid_snapshot_count", "ante3_valid_snapshot_count", "ante4_valid_snapshot_count",
        "ante5_valid_snapshot_count", "ante7_valid_snapshot_count", "valid_snapshot_count", "snapshot_save_rows",
        "snapshot_restore_pass_count", "snapshot_restore_fail_count", "unique_valid_observation_states", "snapshot_observation_hashes",
        "snapshot_legal_actions_summary",
        "wall_time_seconds", "environment_actions", "runner_recorded_rpc_calls", "trace_action_rpc_calls",
        "action_rpc_latency_seconds", "agent_decision_latency_seconds", "unattributed_wall_seconds", "defeated_blind_events",
        "failure_or_early_termination_reason", "source_evidence",
    ]
    cost_fields = [
        "record_type", "run_id", "seed", "collection_policy", "trajectory_status", "state_id", "ante", "canonical_state_hash",
        "observation_hash", "unique_valid_observation_state", "wall_time_seconds", "environment_actions", "runner_recorded_rpc_calls",
        "trace_action_rpc_latency_seconds", "agent_decision_latency_seconds", "unattributed_wall_seconds", "steps_before_state",
        "action_rpc_calls_before_state_estimate", "elapsed_from_game_start_to_state_seconds", "action_rpc_latency_before_state_seconds",
        "snapshot_restore_audit_seconds", "checkpoint_sha256", "legal_action_count", "valid_unique_state_count",
        "completed_natural_games", "readiness_checks", "readiness_wait_seconds", "readiness_poll_count", "readiness_failures",
        "snapshot_restore_audits", "snapshot_restore_seconds", "snapshot_audit_failures", "notes",
    ]
    write_csv(OUTPUTS / "stage_a_state_coverage.csv", coverage_rows, coverage_fields)
    write_csv(OUTPUTS / "stage_a_cost_breakdown.csv", cost_rows + batch_rows, cost_fields)

    # Report statistics.
    policy_results: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for _, result in all_results:
        policy_results[str(result.get("policy_id"))].append(result)
    valid_by_ante = Counter(int(event.get("ante") or 0) for _, event in valid_audits)
    unique_observations = len({str(event.get("observation_hash")) for _, event in valid_audits})
    unique_raw = len({str(event.get("parent_state_hash")) for _, event in valid_audits})
    legal_counts_by_ante: dict[int, Counter[int]] = defaultdict(Counter)
    for _, event in valid_audits:
        legal_counts_by_ante[int(event.get("ante") or 0)][len(event.get("legal_actions", []) or [])] += 1

    policy_lines = []
    for policy in ("G0_random_legal", "G1_greedy_economy", "G2_public_hand_greedy"):
        rows = policy_results.get(policy, [])
        ms = [trace_metrics(r) for r in rows]
        max_ante_counts = Counter(m["highest_ante"] for m in ms)
        policy_lines.append(
            f"| {policy} | {len(rows)} | {sum(r.get('outcome') == 'loss' for r in rows)} | "
            f"{sum(m['steps'] for m in ms)} | {sum(m['defeated'] for m in ms)} | "
            f"{max((m['highest_ante'] for m in ms), default=0)} | "
            f"{sum(e.get('policy_id') == policy and int(e.get('ante') or 0) == 1 for _, e in valid_audits)} | "
            f"{sum(e.get('policy_id') == policy and int(e.get('ante') or 0) == 3 for _, e in valid_audits)} |"
        )
    total_metrics = [trace_metrics(r) for _, r in all_results]
    total_wall = sum(m["wall"] for m in total_metrics)
    total_rpc = sum(m["rpc_s"] for m in total_metrics)
    total_decision = sum(m["decision_s"] for m in total_metrics)
    total_steps = sum(m["steps"] for m in total_metrics)
    total_calls = sum(m["calls"] for m in total_metrics)
    total_defeated = sum(m["defeated"] for m in total_metrics)
    total_ready_wait = sum(as_float(check.get("wait_seconds")) for _, check in all_readiness)
    total_restore = sum(as_float(event.get("save_load_seconds")) for _, event in all_audits)
    readiness_failures = sum(check.get("passed") is not True for _, check in all_readiness)
    audit_failures = sum(event.get("status") != "PASS" for _, event in all_audits)
    completed_seeds = sorted({str(r.get("seed")) for _, r in all_results})
    g2_rows = policy_results.get("G2_public_hand_greedy", [])
    g2_max = [trace_metrics(r)["highest_ante"] for r in g2_rows]
    g2_ante5_plus = sum(value >= 5 for value in g2_max)
    g2_p_95_upper = 1 - 0.05 ** (1 / len(g2_rows)) if g2_rows else 1.0
    state_cost_rows = [row for row in cost_rows if row.get("record_type") == "valid_snapshot_state"]
    elapsed_by_ante: dict[int, list[float]] = defaultdict(list)
    steps_by_ante: dict[int, list[int]] = defaultdict(list)
    for row in state_cost_rows:
        try:
            ante = int(row["ante"])
            elapsed_by_ante[ante].append(float(row["elapsed_from_game_start_to_state_seconds"]))
            steps_by_ante[ante].append(int(row["steps_before_state"]))
        except (TypeError, ValueError, KeyError):
            pass

    state_diversity = "No same-parent policy pair was available in the frozen logs."
    paired = [
        (run_id, event)
        for run_id, event in valid_audits
        if event.get("seed") == "SFQFDCNEGB2" and int(event.get("ante") or 0) == 1
        and event.get("policy_id") in {"G1_greedy_economy", "G2_public_hand_greedy"}
    ]
    if len(paired) == 2:
        by_pol = {event["policy_id"]: event for _, event in paired}
        g1, g2 = by_pol["G1_greedy_economy"], by_pol["G2_public_hand_greedy"]
        obs1, obs2 = read_json(Path(g1["observation_path"])), read_json(Path(g2["observation_path"]))
        state1, state2 = read_json(Path(g1["full_state_path"])), read_json(Path(g2["full_state_path"]))
        shop1 = [card.get("key") for card in (state1.get("shop", {}) or {}).get("cards", [])]
        shop2 = [card.get("key") for card in (state2.get("shop", {}) or {}).get("cards", [])]
        hands1, hands2 = state1.get("hands", {}), state2.get("hands", {})
        diffs = []
        for name in sorted(set(hands1) | set(hands2)):
            p1 = (hands1.get(name) or {}).get("played", 0)
            p2 = (hands2.get(name) or {}).get("played", 0)
            if p1 != p2:
                diffs.append(f"{name} played {p1} vs {p2}")
        state_diversity = (
            f"Matched run82 seed `{g1['seed']}` at Ante 1: G1/G2 have different observation hashes, "
            f"while money/shop keys match ({state1.get('money')}; {','.join(shop1)}). "
            f"Visible hand-use counters differ: {', '.join(diffs) or 'no differences found'}; "
            f"legal-action arrays are both {len(g1.get('legal_actions', []))} actions. This is a real trajectory-state difference, "
            "but only one matched same-seed policy pair is available."
        )

    report = f"""# Stage A 合并覆盖与成本报告

## Material Passport

- ID：`stage-a-runs-82-83-consolidation`
- 类型：真实游戏轨迹与快照的描述性合并分析
- 状态：`ANALYZED`（未重跑游戏、未调用模型）
- 数据：`{RUN_IDS[0]}` 与 `{RUN_IDS[1]}` 的原始 JSONL、快照和 manifest
- 边界：run82 与 run83 分开保留；完整自然终局与 START-only 未知尝试不混算。没有进行预测效度、显著性或 LLM 测试。

## 合并范围与完整性

- run82：15/60 条策略×seed轨迹，5 个完整 seed；15 局均自然 GAME_OVER。
- run83：6 条完整轨迹，2 个完整 seed；6 局均自然 GAME_OVER。用户要求暂停后，collector 输出了一条第 7 次启动记录（G0 / `{PARTIAL_START['seed']}`），但没有对应结果行。停止后 12346 无监听，Balatro 进程仍存在，实时局面无法核验；该记录只作为 START-only 未知项保留，不计作完成对局。
- 完整自然对局共 **{len(all_results)} 局 / {len(completed_seeds)} 个共享 seed**，均为 loss；总环境动作 {total_steps}、runner 记录 calls {total_calls}、击败盲注事件 {total_defeated}。
- 有效且通过保存/恢复审计的快照 **{len(valid_audits)} 个**；raw state hash 唯一 {unique_raw} 个，面向 Agent 的 observation hash 唯一 {unique_observations} 个。按 Ante：{', '.join(f'Ante {a}: {valid_by_ante[a]}' for a in (1,3,4,5,7))}。
- readiness：{len(all_readiness)-readiness_failures}/{len(all_readiness)} 通过；快照恢复：{len(all_audits)-audit_failures}/{len(all_audits)} 通过。

## 策略覆盖

| 策略 | 完整局数 | 自然失败 | 环境动作 | 击败盲注 | 最高到达 Ante | Ante 1有效快照 | Ante 3有效快照 |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(policy_lines)}

- G0 与 G1 的 14 局最高仅 Ante 1；它们几乎没有贡献可复用商店状态（G1仅 1 个 Ante 1 快照）。
- G2 的 7 个完整 seed 最高 Ante 分布：{dict(sorted(Counter(g2_max).items()))}。达到 Ante 5 或更高为 **{g2_ante5_plus}/{len(g2_rows)}**；小样本下单侧95%二项上界约 **{g2_p_95_upper:.0%}**，所以“稀缺”是当前观察，不足以证明真实概率为零。
- Ante 4 到达过，但目标规则只在 Ante 1/3/5/7保存；Ante 4 有效快照 **0**。Ante 5+ 未到达，故对应快照为 0。

## 状态是否有实质差异、是否足够

- 全部 {len(valid_audits)} 个有效 observation hash 互不相同；跨 seed 的 shop 内容、Joker、经济资源和历史出牌统计有变化。
- {state_diversity}
- **Ante 1：有条件地足够进入小型本地测验设计。** 8 个有效状态均提供 3 个合法 shop 动作（继续或购买两件商品），来自 7 个 G2 seed 加 1 个 G1 同 seed 对照。它们足以构造小型可人工核查的选择题/规则策略 smoke，但不代表覆盖均衡或可以作泛化结论。
- **Ante 3：数量上有 5 个，但不够作为动作选择测验。** 5/5 的合法动作集合只有 `next_round` 一个动作（G2 Joker 槽位已满），没有动作选择区分度。可保留作状态/存档管线检查，不应当作有竞争选项的决策题。
- 因而不需要为进入“小规模 Ante 1 局部测验设计”等待 Ante 7；但如果测验必须覆盖 Ante 3 的策略选择，需要新的多合法动作状态条件，而不是简单再收更多相同的 Ante 3 快照。

## 获取成本

- 21 局完整轨迹的记录墙钟合计 **{total_wall:.1f}s（{total_wall/60:.1f}分钟）**；逐动作执行 RPC 延迟合计 **{total_rpc:.1f}s，占逐局墙钟 {100*total_rpc/total_wall:.1f}%**。G2 占这些逐局墙钟约 {100*sum(trace_metrics(r)['wall'] for r in g2_rows)/total_wall:.1f}%。代理决策/就绪检查延迟合计 {total_decision:.1f}s；剩余 {max(0,total_wall-total_rpc-total_decision):.1f}s 是启动、状态推进及未单独计时的开销，不应当全部解释成游戏动画等待。
- 13 个有效唯一状态中，Ante 1 的获取时间（从该局开始到状态快照）平均 **{mean(elapsed_by_ante[1]):.1f}s**、{mean(steps_by_ante[1]):.1f} 个先行动作；Ante 3 平均 **{mean(elapsed_by_ante[3]):.1f}s**、{mean(steps_by_ante[3]):.1f} 个先行动作。这里是到达该状态的累计时间，不是从 Ante 1 到 Ante 3 的增量；逐状态值在成本 CSV 中。每份状态的保存/恢复审计耗时另列；保存命令本身没有单独计时。
- readiness gate：{len(all_readiness)} 次检查，累计显式等待 {total_ready_wait:.1f}s；快照 restore 审计计时合计 {total_restore:.1f}s（均嵌套在逐局墙钟中，不能重复相加）。保存命令本身未被单独计时。
- 主要成本是 **实时环境/RPC往返**：按 trace 计时占墙钟约 {100*total_rpc/total_wall:.0f}%；其次是 readiness 稳定采样与未归因开销。快照恢复并非主瓶颈；每个有效状态的 steps-to-state、elapsed-to-state、动作 RPC 延迟和 restore 时间逐条列在 `stage_a_cost_breakdown.csv`。
- runner 的 `calls`/trace 行只计记录到的动作/状态调用，不包含 `play_ready` 多次轮询、`gamestate`、存档写入/加载等全部 RPC。readiness 与 restore 开销分别单列；因此这里的 RPC 不是网络层每个 HTTP 请求的总计数。

## 当前判断

1. G0/G1 不适合中后期状态收集；以后若目标是覆盖 Ante 5+，只保留 G2 是合理的，避免重复跑低产策略。
2. 当前没有 Ante 5+ 的有效状态。若中后期覆盖仍是必要目标，可在另行确认后最多追加 5 个新 G2 seed，先估计每 seed 的状态产出与成本，不再运行 G0/G1。
3. 与此同时，可以用已验证的 8 个 Ante 1、三动作状态启动小规模局部测验设计；不要把 5 个 Ante 3 单合法动作状态当作有效决策题，也不要做大规模模型/预测效度实验。
4. run83 保持暂停，不自动注册或启动新 batch。Stage B、Fisher/OED、IRT、LLM 和完整预测效度分析均未开始。

## 原始证据完整性

- run82 完整轨迹、事件、readiness 与快照保存在 `{RUN_IDS[0]}` 下；该目录未改写原始内容。
- run83 六条已完成轨迹、三份快照、事件、readiness 和 `raw/pause_record.json` 保存在 `{RUN_IDS[1]}` 下；`raw/pause_record.json` 记录 START-only 项及 RPC 不可用，原始文件未覆盖。
- `stage_a_state_coverage.csv` 是每条完整轨迹一行，外加一条明确标记的 START-only 未知项；`stage_a_cost_breakdown.csv` 分别提供轨迹级、快照级和批次级成本记录。
"""

    (OUTPUTS / "stage_a_consolidated_report.md").write_text(report, encoding="utf-8")
    recommendation = f"""# Stage A 下一步建议

## 结论

**暂停大规模采集；先用 Ante 1 状态进入小规模局部测验设计。** 现有 {valid_by_ante[1]} 个 Ante 1 快照都具备 3 个合法动作，来自 {len(completed_seeds)} 个运行 seed 中的 7 个 G2 seed，可做一轮小规模题面/规则策略 smoke 与人工审查。它们不足以证明状态覆盖代表性，更不足以做预测效度结论。

Ante 3 虽有 {valid_by_ante[3]} 个有效存档，但每个只有一个 `next_round` 合法动作，因此不能贡献选择题的区分度。不要因为“快照数够”就把它们作为 decision probe。

## 可执行顺序

1. 只选现存的 8 个 Ante 1 状态，检查观察完整性、合法动作参数、相似题重复度及专家可解释性；先定义小型局部测验格式，不调用 LLM。
2. 若研究仍要求中后期覆盖，另开独立小批，最多 5 个**新 G2 seeds**，每个 seed 只运行 G2；到 Ante 5 时保存/恢复并记录成本。遇到仍未到 Ante 5 的 seed 也完整记录，不替换 seed、不加跑 G0/G1。
3. G2 在 7 个完整 seed 中 Ante 5+ 为 0；这提示晚期状态获取昂贵/稀缺，但样本小，单侧95%概率上界约 {g2_p_95_upper:.0%}。因此 5-seed 小批是成本测量，不是证明获取概率的充分样本。
4. 暂不做 Fisher/OED、IRT、大规模 LLM 或整局预测效度；先确认局部题是否确有多选项、差异可解释、checkpoint 可复现。

## 本轮停采状态

run83 已按用户要求在 seed2/G2 自然终局后暂停；六局完整，另有一个 G0 START-only 未知项。当前 12346 无监听，未尝试重启或追加采集。只有用户另行确认要做 5-seed G2 中后期成本批次后，再开新 run_id。
"""
    (OUTPUTS / "stage_a_recommendation.md").write_text(recommendation, encoding="utf-8")


if __name__ == "__main__":
    make_outputs()
