from __future__ import annotations

import json
import os
import random
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Protocol

from .schemas import ActionSpec, GameCase, action_key
from .observations import agent_observation
from .nonshop_v2 import PublicHandHeuristic


SYSTEM_PROMPT = """
You are choosing exactly one legal action in a Balatro shop state. Optimize the
chance of surviving the next two blinds while preserving useful economy. Return
only a JSON object with the zero-based `legal_action_index` of one entry in
legal_actions. Do not invent hidden state or rewrite the action arguments.
""".strip()
PROMPT_VERSION = "balatro-cf-system-v1"
ACTION_SCHEMA_VERSION = "balatro-cf-action-v1"


ACTION_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "legal_action_index": {"type": "integer", "minimum": 0},
    },
    "required": ["legal_action_index"],
    "additionalProperties": False,
}


@dataclass(slots=True)
class AgentDecision:
    action: ActionSpec | None
    raw_response: str
    tokens: int = 0
    estimated_cost_usd: float = 0.0
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class DecisionAgent(Protocol):
    agent_id: str
    source: str

    def choose_action(self, case: GameCase, *, repeat_index: int) -> AgentDecision:
        ...


def _extract_json_object(text: str) -> dict[str, Any]:
    stripped = text.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", stripped, flags=re.DOTALL)
    if fenced:
        stripped = fenced.group(1)
    try:
        value = json.loads(stripped)
    except json.JSONDecodeError:
        start = stripped.find("{")
        end = stripped.rfind("}")
        if start < 0 or end <= start:
            raise ValueError("model response contains no JSON object")
        value = json.loads(stripped[start : end + 1])
    if not isinstance(value, dict):
        raise ValueError("model response must be a JSON object")
    return value


def parse_decision(
    text: str, legal_actions: list[ActionSpec] | None = None
) -> ActionSpec:
    value = _extract_json_object(text)
    if "legal_action_index" in value:
        if legal_actions is None:
            raise ValueError("legal_actions are required for index-based output")
        index = int(value["legal_action_index"])
        if not 0 <= index < len(legal_actions):
            raise ValueError(f"legal_action_index out of range: {index}")
        return legal_actions[index]
    # Backward-compatible parser for archived runs and non-strict local servers.
    return ActionSpec.from_dict(value)


def _legal_or_error(case: GameCase, action: ActionSpec) -> str | None:
    legal = {action_key(item) for item in case.legal_actions}
    return None if action_key(action) in legal else "chosen action is not in legal_actions"


class RandomLegalAgent:
    source = "offline_baseline"

    def __init__(self, agent_id: str = "random", seed: int = 0) -> None:
        self.agent_id = agent_id
        self.seed = seed

    def choose_action(self, case: GameCase, *, repeat_index: int) -> AgentDecision:
        rng = random.Random(f"{self.seed}:{case.case_id}:{repeat_index}")
        action = rng.choice(case.legal_actions)
        return AgentDecision(
            action=action,
            raw_response=json.dumps(action.to_dict()),
            metadata={"baseline_seed": self.seed},
        )


class GreedyEconomyAgent:
    """Transparent rule baseline; it never reads rollout reference values."""

    source = "offline_baseline"

    def __init__(self, agent_id: str = "greedy_economy") -> None:
        self.agent_id = agent_id

    def choose_action(self, case: GameCase, *, repeat_index: int) -> AgentDecision:
        del repeat_index
        money = float(case.state_before.get("money", 0))
        joker_area = case.state_before.get("jokers", {})
        if "joker_slots_available" in case.state_before:
            slots = int(case.state_before["joker_slots_available"])
        elif isinstance(joker_area, dict):
            slots = max(
                0,
                int(joker_area.get("limit", 0)) - int(joker_area.get("count", 0)),
            )
        else:
            slots = 0
        shop_items = case.state_before.get("shop_items")
        if not isinstance(shop_items, list):
            shop_area = case.state_before.get("shop", {})
            shop_items = shop_area.get("cards", []) if isinstance(shop_area, dict) else []
        affordable: list[tuple[float, ActionSpec]] = []
        for action in case.legal_actions:
            if action.action != "buy":
                continue
            index = int(action.arguments.get("card", -1))
            item = (
                shop_items[index]
                if isinstance(shop_items, list) and 0 <= index < len(shop_items)
                else {}
            )
            if not isinstance(item, dict):
                item = {}
            cost = item.get("cost", {})
            price = float(item.get("price", cost.get("buy", money + 1)))
            kind = str(item.get("kind", item.get("set", ""))).casefold()
            if price <= money and (kind != "joker" or slots > 0):
                affordable.append((price, action))
        if affordable:
            chosen = min(affordable, key=lambda item: item[0])[1]
        else:
            chosen = next(
                (item for item in case.legal_actions if item.action == "next_round"),
                case.legal_actions[0],
            )
        return AgentDecision(
            action=chosen,
            raw_response=json.dumps(chosen.to_dict()),
            metadata={"policy": "cheapest_affordable_then_next_round"},
        )


class PublicHandGreedyAgent:
    """Full-game collector: public-hand heuristic outside the shop, greedy in shop."""

    source = "offline_baseline"

    def __init__(self, agent_id: str = "public_hand_greedy") -> None:
        self.agent_id = agent_id
        self.hand_policy = PublicHandHeuristic()
        self.shop_policy = GreedyEconomyAgent(agent_id=f"{agent_id}_shop")

    def choose_action(self, case: GameCase, *, repeat_index: int) -> AgentDecision:
        if str(case.state_before.get("state", "")) == "SHOP":
            decision = self.shop_policy.choose_action(case, repeat_index=repeat_index)
            decision.metadata = {
                **decision.metadata,
                "collector_policy": "public_hand_heuristic_v2_plus_greedy_economy_shop",
                "hand_controller_version": self.hand_policy.version,
            }
            return decision

        try:
            action, details = self.hand_policy.choose(case.state_before)
        except Exception as exc:
            return AgentDecision(
                action=None,
                raw_response="",
                error=f"{type(exc).__name__}: {exc}",
                metadata={
                    "collector_policy": "public_hand_heuristic_v2_plus_greedy_economy_shop",
                    "hand_controller_version": self.hand_policy.version,
                },
            )

        legal = {action_key(candidate) for candidate in case.legal_actions}
        error = None if action_key(action) in legal else "public-hand heuristic action is outside the enumerated action set"
        return AgentDecision(
            action=action if error is None else None,
            raw_response=json.dumps(action.to_dict(), ensure_ascii=False),
            error=error,
            metadata={
                "collector_policy": "public_hand_heuristic_v2_plus_greedy_economy_shop",
                "hand_controller_version": self.hand_policy.version,
                **details,
            },
        )


class RolloutReferenceAgent:
    source = "offline_reference"

    def __init__(self, agent_id: str = "rollout_reference") -> None:
        self.agent_id = agent_id

    def choose_action(self, case: GameCase, *, repeat_index: int) -> AgentDecision:
        del repeat_index
        chosen = max(
            case.legal_actions,
            key=lambda item: case.reference_action_values[action_key(item)],
        )
        return AgentDecision(
            action=chosen,
            raw_response=json.dumps(chosen.to_dict()),
            metadata={"policy": "rollout_reference_upper_bound"},
        )


def _prompt(case: GameCase) -> str:
    return json.dumps(
        {
            "observation": agent_observation(case.state_before),
            "legal_actions": [item.to_dict() for item in case.legal_actions],
        },
        ensure_ascii=False,
        sort_keys=False,
    )


def _post_json(url: str, payload: dict[str, Any], api_key: str, timeout: float) -> dict[str, Any]:
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            value = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"model endpoint returned HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ConnectionError(f"cannot reach model endpoint {url}: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError("model endpoint returned a non-object JSON response")
    return value


class OpenAIResponsesAgent:
    """OpenAI Responses API adapter using strict structured output."""

    source = "live_model"

    def __init__(
        self,
        *,
        model: str,
        agent_id: str | None = None,
        api_key_env: str = "OPENAI_API_KEY",
        base_url: str = "https://api.openai.com/v1",
        timeout_seconds: float = 120.0,
        temperature: float = 0.0,
        input_cost_per_million: float = 0.0,
        output_cost_per_million: float = 0.0,
    ) -> None:
        self.model = model
        self.agent_id = agent_id or model
        self.api_key_env = api_key_env
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.temperature = temperature
        self.input_cost_per_million = input_cost_per_million
        self.output_cost_per_million = output_cost_per_million

    def choose_action(self, case: GameCase, *, repeat_index: int) -> AgentDecision:
        del repeat_index
        api_key = os.environ.get(self.api_key_env, "")
        if not api_key:
            return AgentDecision(None, "", error=f"missing environment variable {self.api_key_env}")
        payload = {
            "model": self.model,
            "instructions": SYSTEM_PROMPT,
            "input": _prompt(case),
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "balatro_action",
                    "strict": True,
                    "schema": ACTION_JSON_SCHEMA,
                }
            },
            "store": False,
            "temperature": self.temperature,
        }
        try:
            response = _post_json(
                f"{self.base_url}/responses", payload, api_key, self.timeout_seconds
            )
            chunks = [
                content.get("text", "")
                for item in response.get("output", [])
                if item.get("type") == "message"
                for content in item.get("content", [])
                if content.get("type") == "output_text"
            ]
            raw = "".join(chunks)
            action = parse_decision(raw, case.legal_actions)
            illegal = _legal_or_error(case, action)
            usage = response.get("usage", {})
            input_tokens = int(usage.get("input_tokens", 0))
            output_tokens = int(usage.get("output_tokens", 0))
            cost = (
                input_tokens * self.input_cost_per_million
                + output_tokens * self.output_cost_per_million
            ) / 1_000_000
            return AgentDecision(
                action,
                raw,
                tokens=input_tokens + output_tokens,
                estimated_cost_usd=cost,
                error=illegal,
                metadata={
                    "response_id": response.get("id"),
                    "model": self.model,
                    "adapter": "openai_responses",
                    "provider_host": urllib.parse.urlparse(self.base_url).netloc,
                    "prompt_version": PROMPT_VERSION,
                    "action_schema_version": ACTION_SCHEMA_VERSION,
                    "temperature": self.temperature,
                },
            )
        except Exception as exc:  # keep failed calls as auditable run records
            return AgentDecision(None, "", error=f"{type(exc).__name__}: {exc}")


class OpenAICompatibleChatAgent:
    """Chat Completions adapter for local Qwen/Ollama/vLLM-style endpoints."""

    source = "live_model"

    def __init__(
        self,
        *,
        model: str,
        agent_id: str | None = None,
        base_url: str = "http://127.0.0.1:8000/v1",
        api_key_env: str = "LOCAL_LLM_API_KEY",
        timeout_seconds: float = 120.0,
    ) -> None:
        self.model = model
        self.agent_id = agent_id or model
        self.base_url = base_url.rstrip("/")
        self.api_key_env = api_key_env
        self.timeout_seconds = timeout_seconds

    def choose_action(self, case: GameCase, *, repeat_index: int) -> AgentDecision:
        del repeat_index
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": _prompt(case)},
            ],
            "temperature": 0,
            "response_format": {"type": "json_object"},
        }
        # Ollama/Qwen exposes a separate reasoning channel. Disable it for this
        # action-only benchmark so the frozen JSON action budget is not consumed
        # by hidden chain-of-thought tokens; prompt/schema remain unchanged.
        if "11434" in self.base_url:
            payload["think"] = False
        try:
            response = _post_json(
                f"{self.base_url}/chat/completions",
                payload,
                os.environ.get(self.api_key_env, ""),
                self.timeout_seconds,
            )
            raw = str(response["choices"][0]["message"]["content"])
            action = parse_decision(raw, case.legal_actions)
            usage = response.get("usage", {})
            tokens = int(usage.get("total_tokens", 0))
            return AgentDecision(
                action,
                raw,
                tokens=tokens,
                error=_legal_or_error(case, action),
                metadata={
                    "response_id": response.get("id"),
                    "model": self.model,
                    "adapter": "openai_compatible_chat",
                    "provider_host": urllib.parse.urlparse(self.base_url).netloc,
                    "prompt_version": PROMPT_VERSION,
                    "action_schema_version": ACTION_SCHEMA_VERSION,
                    "temperature": 0,
                    "thinking": False if "11434" in self.base_url else None,
                },
            )
        except Exception as exc:
            return AgentDecision(None, "", error=f"{type(exc).__name__}: {exc}")
