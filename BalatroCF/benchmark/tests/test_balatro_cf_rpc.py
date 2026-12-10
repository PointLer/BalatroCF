import io
import json

import pytest

from balatro_cf.rpc import BalatroBotClient, BalatroBotError


class FakeResponse:
    def __init__(self, data):
        self.payload = json.dumps(data).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return self.payload


def test_rpc_client_sends_jsonrpc_request(monkeypatch):
    captured = {}

    def fake_urlopen(request, timeout):
        captured["request"] = json.loads(request.data.decode("utf-8"))
        captured["timeout"] = timeout
        return FakeResponse({"jsonrpc": "2.0", "result": {"status": "ok"}, "id": 1})

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    client = BalatroBotClient(timeout_seconds=7)
    assert client.health() == {"status": "ok"}
    assert captured["request"]["method"] == "health"
    assert captured["request"]["jsonrpc"] == "2.0"
    assert captured["timeout"] == 7


def test_rpc_error_is_not_silently_retried(monkeypatch):
    def fake_urlopen(_request, timeout):
        del timeout
        return FakeResponse(
            {
                "jsonrpc": "2.0",
                "error": {"code": -32001, "message": "NOT_ALLOWED"},
                "id": 1,
            }
        )

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    with pytest.raises(BalatroBotError, match="NOT_ALLOWED"):
        BalatroBotClient().call("buy", {"card": 0})


def test_set_rejects_unknown_debug_field():
    with pytest.raises(ValueError, match="unsupported"):
        BalatroBotClient().set_values(joker_slots=9)
