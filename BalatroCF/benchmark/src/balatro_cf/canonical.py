from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any


DEFAULT_VOLATILE_KEYS = {
    "timestamp",
    "request_id",
    "rpc_id",
    "animation",
    "animation_state",
    "ui",
}


def canonicalize(
    value: Any, *, ignored_keys: set[str] | None = None
) -> Any:
    """Remove volatile keys and normalize mappings without reordering lists."""

    ignored = DEFAULT_VOLATILE_KEYS if ignored_keys is None else ignored_keys
    if isinstance(value, Mapping):
        return {
            str(key): canonicalize(child, ignored_keys=ignored)
            for key, child in sorted(value.items(), key=lambda item: str(item[0]))
            if str(key) not in ignored
        }
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return [canonicalize(item, ignored_keys=ignored) for item in value]
    return value


def canonical_json(value: Any, *, ignored_keys: set[str] | None = None) -> str:
    return json.dumps(
        canonicalize(value, ignored_keys=ignored_keys),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def state_hash(value: Any, *, ignored_keys: set[str] | None = None) -> str:
    payload = canonical_json(value, ignored_keys=ignored_keys).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def reverse_mapping_order(value: Any) -> Any:
    """Create a semantically identical but differently ordered JSON structure."""

    if isinstance(value, Mapping):
        return {
            key: reverse_mapping_order(child)
            for key, child in reversed(list(value.items()))
        }
    if isinstance(value, list):
        return [reverse_mapping_order(item) for item in value]
    return deepcopy(value)


def diff_paths(left: Any, right: Any, path: str = "$") -> list[str]:
    """Return changed JSON paths while treating mapping key order as irrelevant."""

    if isinstance(left, Mapping) and isinstance(right, Mapping):
        paths: list[str] = []
        for key in sorted(set(left) | set(right), key=str):
            child_path = f"{path}.{key}"
            if key not in left or key not in right:
                paths.append(child_path)
            else:
                paths.extend(diff_paths(left[key], right[key], child_path))
        return paths
    if isinstance(left, list) and isinstance(right, list):
        paths = []
        if len(left) != len(right):
            paths.append(f"{path}.length")
        for index, (a, b) in enumerate(zip(left, right)):
            paths.extend(diff_paths(a, b, f"{path}[{index}]"))
        return paths
    return [] if left == right else [path]
