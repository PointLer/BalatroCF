from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from .scoring import aggregate_runs
from .schemas import DecisionRun, GameCase


def _pct(value: float | None) -> str:
    return "N/A" if value is None else f"{100 * value:.1f}%"


def render_markdown(summary: Mapping[str, Any]) -> str:
    lines = [
        "# Balatro-CF 评测报告",
        "",
        "## Material Passport",
        "",
        "- Artifact type: experiment result",
        "- Verification status: ANALYZED",
        f"- Provenance: {summary['provenance']['warning']}",
        "",
        "## 汇总",
        "",
        f"共 {summary['counts']['cases']} 个决策项、{summary['counts']['runs']} 次运行、{summary['counts']['agents']} 个 Agent。",
        "",
        "| Agent | Regret↓ | 合法率↑ | Causal flip↑ | Invariance error↓ | Reliability@3↑ | Tokens | Cost (USD) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for agent_id, item in summary["agents"].items():
        lines.append(
            "| {agent} | {regret:.3f} | {legal} | {flip} | {invariant} | {reliable} | {tokens:.1f} | {cost:.4f} |".format(
                agent=agent_id,
                regret=item["mean_normalized_regret"],
                legal=_pct(item["legal_action_rate"]),
                flip=_pct(item["causal_flip_accuracy"]),
                invariant=_pct(item["invariance_error"]),
                reliable=_pct(item["reliability_at_3"]),
                tokens=item["avg_tokens"],
                cost=item["estimated_cost_usd"],
            )
        )
    lines.extend(
        [
            "",
            "## 按干预类别",
            "",
            "| Agent | 干预 | Regret↓ | Causal flip↑ | Invariance error↓ |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for agent_id, item in summary["agents"].items():
        for intervention, grouped in item["by_intervention"].items():
            lines.append(
                f"| {agent_id} | {intervention} | {grouped['mean_normalized_regret']:.3f} | {_pct(grouped['causal_flip_accuracy'])} | {_pct(grouped['invariance_error'])} |"
            )
    lines.extend(
        [
            "",
            "## 解释边界",
            "",
            "`rollout reference` 是冻结后续策略在两场 Blind 范围内的近似价值，不是全局最优策略。Causal flip 只统计参考最佳动作确实发生变化的配对；Invariance error 检查同一决策在表示层扰动下是否改变。离线基线输出只能证明管线可运行，不能作为模型能力结论。",
            "",
        ]
    )
    return "\n".join(lines)


def write_reports(
    output_dir: str | Path,
    cases: Sequence[GameCase],
    runs: Sequence[DecisionRun],
) -> dict[str, Path]:
    summary = aggregate_runs(cases, runs)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    paths = {
        "summary": output / "balatro_cf_summary.json",
        "report": output / "balatro_cf_report.md",
        "agents": output / "balatro_cf_agents.csv",
    }
    paths["summary"].write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    paths["report"].write_text(render_markdown(summary), encoding="utf-8")
    with paths["agents"].open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "agent_id",
                "runs",
                "mean_normalized_regret",
                "legal_action_rate",
                "causal_flip_accuracy",
                "invariance_error",
                "reliability_at_3",
                "avg_tokens",
                "avg_latency_seconds",
                "estimated_cost_usd",
            ]
        )
        for agent_id, item in summary["agents"].items():
            writer.writerow(
                [
                    agent_id,
                    item["runs"],
                    item["mean_normalized_regret"],
                    item["legal_action_rate"],
                    item["causal_flip_accuracy"],
                    item["invariance_error"],
                    item["reliability_at_3"],
                    item["avg_tokens"],
                    item["avg_latency_seconds"],
                    item["estimated_cost_usd"],
                ]
            )
    return paths
