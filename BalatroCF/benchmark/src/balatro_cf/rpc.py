from __future__ import annotations

import itertools
import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Mapping


class BalatroBotError(RuntimeError):
    def __init__(self, code: int | str, message: str, data: Any = None):
        super().__init__(f"BalatroBot error {code}: {message}")
        self.code = code
        self.message = message
        self.data = data


class BalatroBotClient:
    """Small standard-library JSON-RPC 2.0 client for a local BalatroBot server."""

    def __init__(
        self,
        endpoint: str = "http://127.0.0.1:12346",
        *,
        timeout_seconds: float = 30.0,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._ids = itertools.count(1)

    def call(self, method: str, params: Mapping[str, Any] | None = None) -> Any:
        payload: dict[str, Any] = {
            "jsonrpc": "2.0",
            "method": method,
            "id": next(self._ids),
        }
        if params:
            payload["params"] = dict(params)
        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(
                request, timeout=self.timeout_seconds
            ) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise BalatroBotError(exc.code, detail) from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            raise ConnectionError(
                f"cannot reach BalatroBot at {self.endpoint}: {exc}"
            ) from exc
        if body.get("error"):
            error = body["error"]
            raise BalatroBotError(
                error.get("code", "unknown"),
                str(error.get("message", "unknown error")),
                error.get("data"),
            )
        if "result" not in body:
            raise BalatroBotError("protocol", "response has no result", body)
        return body["result"]

    def health(self) -> Any:
        return self.call("health")

    def gamestate(self) -> dict[str, Any]:
        result = self.call("gamestate")
        if not isinstance(result, dict):
            raise BalatroBotError("protocol", "gamestate result is not an object")
        return result

    def save(self, path: str | Path) -> Any:
        return self.call("save", {"path": str(Path(path).resolve())})

    def load(self, path: str | Path) -> Any:
        return self.call("load", {"path": str(Path(path).resolve())})

    def set_values(self, **values: int | bool) -> dict[str, Any]:
        allowed = {"money", "chips", "ante", "round", "hands", "discards", "shop"}
        unknown = set(values) - allowed
        if unknown:
            raise ValueError(f"unsupported BalatroBot set fields: {sorted(unknown)}")
        if not values:
            raise ValueError("at least one set value is required")
        result = self.call("set", values)
        if not isinstance(result, dict):
            raise BalatroBotError("protocol", "set result is not a game state")
        return result

    def execute(self, action: str, arguments: Mapping[str, Any] | None = None) -> Any:
        return self.call(action, arguments)

    def save_load_fidelity(self, path: str | Path) -> tuple[dict[str, Any], dict[str, Any]]:
        before = self.gamestate()
        self.save(path)
        self.load(path)
        after = self.gamestate()
        return before, after
