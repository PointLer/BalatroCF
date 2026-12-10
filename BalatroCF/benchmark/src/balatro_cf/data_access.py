from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path
from typing import Any

from .schemas import DecisionRun, GameCase


def package_data_path(name: str) -> Path:
    return Path(str(files("balatro_cf").joinpath("data", name)))


def read_json(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_cases(
    path: str | Path | None = None, *, require_reference: bool = True
) -> list[GameCase]:
    source = Path(path) if path else package_data_path("sample_cases.json")
    data = read_json(source)
    if not isinstance(data, list):
        raise ValueError("case file must contain a JSON list")
    cases = [GameCase.from_dict(item) for item in data]
    seen: set[str] = set()
    for case in cases:
        case.validate(require_reference=require_reference)
        if case.case_id in seen:
            raise ValueError(f"duplicate case_id: {case.case_id}")
        seen.add(case.case_id)
    return cases


def load_runs(path: str | Path) -> list[DecisionRun]:
    source = Path(path)
    if source.suffix == ".jsonl":
        rows = [
            json.loads(line)
            for line in source.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    else:
        rows = read_json(source)
    if not isinstance(rows, list):
        raise ValueError("run file must contain a JSON list or JSONL records")
    runs = [DecisionRun.from_dict(item) for item in rows]
    ids: set[str] = set()
    for run in runs:
        if run.run_id in ids:
            raise ValueError(f"duplicate run_id: {run.run_id}")
        ids.add(run.run_id)
    return runs


def write_jsonl(path: str | Path, rows: list[dict[str, Any]]) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    temporary.write_text(
        "".join(
            json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n"
            for row in rows
        ),
        encoding="utf-8",
    )
    temporary.replace(destination)
    return destination
