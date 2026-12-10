from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .agents import (
    GreedyEconomyAgent,
    OpenAICompatibleChatAgent,
    OpenAIResponsesAgent,
    RandomLegalAgent,
    RolloutReferenceAgent,
)
from .audit import audit_dataset
from .canonical import state_hash
from .capture import capture_shop_case
from .data_access import load_cases, load_runs, package_data_path, write_jsonl
from .full_game import run_full_game
from .predictive_validity import load_full_game_results, predictive_validity
from .report import write_reports
from .rpc import BalatroBotClient
from .runner import run_agents
from .runtime import add_runtime_arguments, run_runtime_from_args
from .schemas import ActionSpec


def _agent_from_args(args: argparse.Namespace):
    if args.agent == "random":
        return RandomLegalAgent(agent_id=args.agent_id or "random", seed=args.seed)
    if args.agent == "greedy":
        return GreedyEconomyAgent(agent_id=args.agent_id or "greedy_economy")
    if args.agent == "reference":
        return RolloutReferenceAgent(agent_id=args.agent_id or "rollout_reference")
    if args.agent == "openai-responses":
        if not args.model:
            raise SystemExit("--model is required for openai-responses")
        return OpenAIResponsesAgent(
            model=args.model,
            agent_id=args.agent_id,
            api_key_env=args.api_key_env or "OPENAI_API_KEY",
            base_url=args.base_url or "https://api.openai.com/v1",
            input_cost_per_million=args.input_cost_per_million,
            output_cost_per_million=args.output_cost_per_million,
        )
    if args.agent == "openai-chat":
        if not args.model:
            raise SystemExit("--model is required for openai-chat")
        return OpenAICompatibleChatAgent(
            model=args.model,
            agent_id=args.agent_id,
            api_key_env=args.api_key_env or "LOCAL_LLM_API_KEY",
            base_url=args.base_url or "http://127.0.0.1:8000/v1",
        )
    raise SystemExit(f"unknown agent: {args.agent}")


def _cmd_validate(args: argparse.Namespace) -> int:
    cases = load_cases(args.cases, require_reference=not args.allow_missing_reference)
    audit = audit_dataset(cases)
    print(json.dumps(audit, ensure_ascii=False, indent=2))
    return 0 if audit["valid"] else 1


def _cmd_run(args: argparse.Namespace) -> int:
    cases = load_cases(args.cases)
    agent = _agent_from_args(args)
    runs = run_agents(cases, [agent], repeats=args.repeats)
    path = write_jsonl(args.output, [item.to_dict() for item in runs])
    print(path.resolve())
    return 0


def _cmd_smoke(args: argparse.Namespace) -> int:
    cases = load_cases(args.cases)
    agents = [RandomLegalAgent(seed=args.seed), GreedyEconomyAgent(), RolloutReferenceAgent()]
    runs = run_agents(cases, agents, repeats=3)
    output = Path(args.output_dir)
    run_path = write_jsonl(output / "offline_runs.jsonl", [item.to_dict() for item in runs])
    paths = write_reports(output, cases, runs)
    print(f"runs: {run_path.resolve()}")
    for name, path in paths.items():
        print(f"{name}: {path.resolve()}")
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    cases = load_cases(args.cases)
    runs = []
    for path in args.runs:
        runs.extend(load_runs(path))
    paths = write_reports(args.output_dir, cases, runs)
    for name, path in paths.items():
        print(f"{name}: {path.resolve()}")
    return 0


def _cmd_rpc_health(args: argparse.Namespace) -> int:
    client = BalatroBotClient(args.endpoint, timeout_seconds=args.timeout)
    print(json.dumps(client.health(), ensure_ascii=False, indent=2))
    return 0


def _cmd_hash(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.state).read_text(encoding="utf-8"))
    print(state_hash(data))
    return 0


def _cmd_capture(args: argparse.Namespace) -> int:
    raw_actions = json.loads(Path(args.legal_actions).read_text(encoding="utf-8"))
    if not isinstance(raw_actions, list):
        raise SystemExit("--legal-actions must contain a JSON list")
    actions = [ActionSpec.from_dict(item) for item in raw_actions]
    client = BalatroBotClient(args.endpoint, timeout_seconds=args.timeout)
    case = capture_shop_case(
        client,
        case_id=args.case_id,
        pair_id=args.pair_id,
        seed=args.seed,
        ante=args.ante,
        round_number=args.round,
        checkpoint_path=args.checkpoint,
        legal_actions=actions,
        split=args.split,
    )
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps([case.to_dict()], ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(destination.resolve())
    return 0


def _cmd_fidelity(args: argparse.Namespace) -> int:
    client = BalatroBotClient(args.endpoint, timeout_seconds=args.timeout)
    before, after = client.save_load_fidelity(args.checkpoint)
    before_hash, after_hash = state_hash(before), state_hash(after)
    result = {
        "before_hash": before_hash,
        "after_hash": after_hash,
        "match": before_hash == after_hash,
    }
    print(json.dumps(result, indent=2))
    return 0 if result["match"] else 1


def _cmd_predictive(args: argparse.Namespace) -> int:
    cases = load_cases(args.cases)
    decision_runs = []
    for path in args.runs:
        decision_runs.extend(load_runs(path))
    result = predictive_validity(
        cases, decision_runs, load_full_game_results(args.full_runs)
    )
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(destination.resolve())
    return 0


def _cmd_full_game(args: argparse.Namespace) -> int:
    client = BalatroBotClient(args.endpoint, timeout_seconds=args.timeout)
    agent = _agent_from_args(args)
    seeds = [item.strip() for item in args.seeds.split(",") if item.strip()]
    if not seeds:
        raise SystemExit("--seeds must contain at least one seed")
    results = []
    for seed in seeds:
        results.append(
            run_full_game(
                client, agent, seed=seed, deck=args.deck, stake=args.stake,
                max_steps=args.max_steps,
            ).to_dict()
        )
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in results),
        encoding="utf-8",
    )
    print(destination.resolve())
    return 0 if all(item["outcome"] in {"win", "loss"} for item in results) else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Balatro-CF experiment harness")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate-dataset")
    validate.add_argument("--cases", default=str(package_data_path("sample_cases.json")))
    validate.add_argument("--allow-missing-reference", action="store_true")
    validate.set_defaults(func=_cmd_validate)

    run = subparsers.add_parser("run")
    run.add_argument("--cases", default=str(package_data_path("sample_cases.json")))
    run.add_argument("--agent", choices=["random", "greedy", "reference", "openai-responses", "openai-chat"], required=True)
    run.add_argument("--agent-id")
    run.add_argument("--model")
    run.add_argument("--base-url")
    run.add_argument("--api-key-env")
    run.add_argument("--repeats", type=int, default=3)
    run.add_argument("--input-cost-per-million", type=float, default=0.0)
    run.add_argument("--output-cost-per-million", type=float, default=0.0)
    run.add_argument("--seed", type=int, default=0)
    run.add_argument("--output", required=True)
    run.set_defaults(func=_cmd_run)

    smoke = subparsers.add_parser("smoke")
    smoke.add_argument("--cases", default=str(package_data_path("sample_cases.json")))
    smoke.add_argument("--output-dir", default="outputs/balatro_cf_smoke")
    smoke.add_argument("--seed", type=int, default=0)
    smoke.set_defaults(func=_cmd_smoke)

    report = subparsers.add_parser("report")
    report.add_argument("--cases", default=str(package_data_path("sample_cases.json")))
    report.add_argument("--runs", nargs="+", required=True)
    report.add_argument("--output-dir", required=True)
    report.set_defaults(func=_cmd_report)

    health = subparsers.add_parser("rpc-health")
    health.add_argument("--endpoint", default="http://127.0.0.1:12346")
    health.add_argument("--timeout", type=float, default=5.0)
    health.set_defaults(func=_cmd_rpc_health)

    hash_parser = subparsers.add_parser("state-hash")
    hash_parser.add_argument("state")
    hash_parser.set_defaults(func=_cmd_hash)

    capture = subparsers.add_parser("capture")
    capture.add_argument("--endpoint", default="http://127.0.0.1:12346")
    capture.add_argument("--timeout", type=float, default=30.0)
    capture.add_argument("--case-id", required=True)
    capture.add_argument("--pair-id", required=True)
    capture.add_argument("--seed", required=True)
    capture.add_argument("--ante", type=int, required=True)
    capture.add_argument("--round", type=int, required=True)
    capture.add_argument("--checkpoint", required=True)
    capture.add_argument("--legal-actions", required=True)
    capture.add_argument("--split", choices=["dev", "test", "exploratory"], default="exploratory")
    capture.add_argument("--output", required=True)
    capture.set_defaults(func=_cmd_capture)

    fidelity = subparsers.add_parser("fidelity-check")
    fidelity.add_argument("--endpoint", default="http://127.0.0.1:12346")
    fidelity.add_argument("--timeout", type=float, default=30.0)
    fidelity.add_argument("--checkpoint", required=True)
    fidelity.set_defaults(func=_cmd_fidelity)

    predictive = subparsers.add_parser("predictive-validity")
    predictive.add_argument("--cases", required=True)
    predictive.add_argument("--runs", nargs="+", required=True)
    predictive.add_argument("--full-runs", required=True)
    predictive.add_argument("--output", required=True)
    predictive.set_defaults(func=_cmd_predictive)

    full_game = subparsers.add_parser("full-game")
    full_game.add_argument("--endpoint", default="http://127.0.0.1:12346")
    full_game.add_argument("--timeout", type=float, default=60.0)
    full_game.add_argument("--agent", choices=["random", "greedy", "openai-chat", "openai-responses"], required=True)
    full_game.add_argument("--agent-id")
    full_game.add_argument("--model")
    full_game.add_argument("--base-url")
    full_game.add_argument("--api-key-env")
    full_game.add_argument("--input-cost-per-million", type=float, default=0.0)
    full_game.add_argument("--output-cost-per-million", type=float, default=0.0)
    full_game.add_argument("--seed", type=int, default=0)
    full_game.add_argument("--seeds", required=True, help="comma-separated fixed seeds")
    full_game.add_argument("--deck", default="RED")
    full_game.add_argument("--stake", default="WHITE")
    full_game.add_argument("--max-steps", type=int, default=400)
    full_game.add_argument("--output", required=True)
    full_game.set_defaults(func=_cmd_full_game)

    runtime = subparsers.add_parser(
        "runtime",
        help="launch the shared BalatroBot runtime in experiment or watch mode",
    )
    add_runtime_arguments(runtime)
    runtime.set_defaults(func=run_runtime_from_args)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
