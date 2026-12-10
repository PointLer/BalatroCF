"""Versioned, leakage-aware C-PRED/C-INC analysis pipeline.

The implementation is deliberately small.  It operates on response matrices
whose rows are already produced by an upstream evaluator; it does not call a
model or a game.  The dry-run fixture is therefore software validation only.
All selection decisions are made from training rows, while the selected item
identifiers are then applied to held-out model groups.
"""

from __future__ import annotations

import csv
import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean
from typing import Iterable, Mapping, Sequence


PIPELINE_VERSION = "c_pred_pipeline_v0.1"


@dataclass(frozen=True, slots=True)
class ProbeResponse:
    model_group: str
    model_id: str
    parent_id: str
    item_id: str
    family: str
    branch: str
    probe_value: float
    external_outcome: float
    fixture: bool = False


@dataclass(frozen=True, slots=True)
class Split:
    split_id: str
    train_model_groups: tuple[str, ...]
    test_model_groups: tuple[str, ...]
    train_parent_ids: tuple[str, ...]
    test_parent_ids: tuple[str, ...]
    selector_training_row_ids: tuple[str, ...]
    provenance: Mapping[str, object]


@dataclass(frozen=True, slots=True)
class Selection:
    method: str
    family: str
    selected_items: tuple[str, ...]
    calls: int
    budget_calls: int
    selector_training_row_ids: tuple[str, ...]
    selector_training_model_groups: tuple[str, ...]


def row_id(row: ProbeResponse) -> str:
    return f"{row.model_group}:{row.item_id}:{row.branch}"


def _group_rows(rows: Iterable[ProbeResponse], groups: set[str]) -> list[ProbeResponse]:
    return [row for row in rows if row.model_group in groups]


def make_model_group_splits(
    rows: Sequence[ProbeResponse],
    *,
    test_groups: Sequence[str],
    split_id: str = "model_holdout_0",
) -> Split:
    """Create a split with whole model groups held out.

    Parent ids are also kept whole across the split.  If a parent is observed
    for both model groups (the expected matrix layout), it is listed in both
    provenance sets but its *response rows* remain on their model side; this is
    intentional for model-held-out prediction.  The selector can only read
    training model-group rows.
    """

    all_groups = tuple(sorted({row.model_group for row in rows}))
    held = set(test_groups)
    if not held or not held.issubset(set(all_groups)):
        raise ValueError("test_groups must be non-empty and present in rows")
    train = tuple(group for group in all_groups if group not in held)
    test = tuple(group for group in all_groups if group in held)
    train_rows = _group_rows(rows, set(train))
    test_rows = _group_rows(rows, set(test))
    train_parents = tuple(sorted({row.parent_id for row in train_rows}))
    test_parents = tuple(sorted({row.parent_id for row in test_rows}))
    return Split(
        split_id=split_id,
        train_model_groups=train,
        test_model_groups=test,
        train_parent_ids=train_parents,
        test_parent_ids=test_parents,
        selector_training_row_ids=tuple(sorted(row_id(row) for row in train_rows)),
        provenance={
            "pipeline_version": PIPELINE_VERSION,
            "split_type": "base_model_group_holdout",
            "test_groups": list(test),
            "train_groups": list(train),
        },
    )


def make_parent_splits(
    rows: Sequence[ProbeResponse],
    *,
    test_parent_ids: Sequence[str],
    split_id: str = "parent_holdout_0",
) -> Split:
    """Create a split in which every branch of a parent stays together."""

    all_parents = tuple(sorted({row.parent_id for row in rows}))
    held = set(test_parent_ids)
    if not held or not held.issubset(set(all_parents)):
        raise ValueError("test_parent_ids must be non-empty and present in rows")
    train_parent_ids = tuple(parent for parent in all_parents if parent not in held)
    test_parent_ids_tuple = tuple(parent for parent in all_parents if parent in held)
    train_rows = [row for row in rows if row.parent_id in set(train_parent_ids)]
    test_rows = [row for row in rows if row.parent_id in set(test_parent_ids_tuple)]
    train_groups = tuple(sorted({row.model_group for row in train_rows}))
    test_groups = tuple(sorted({row.model_group for row in test_rows}))
    return Split(
        split_id=split_id,
        train_model_groups=train_groups,
        test_model_groups=test_groups,
        train_parent_ids=train_parent_ids,
        test_parent_ids=test_parent_ids_tuple,
        selector_training_row_ids=tuple(sorted(row_id(row) for row in train_rows)),
        provenance={
            "pipeline_version": PIPELINE_VERSION,
            "split_type": "parent_group_holdout",
            "test_parent_ids": list(test_parent_ids_tuple),
            "train_parent_ids": list(train_parent_ids),
        },
    )


def assert_parent_group_separation(rows: Sequence[ProbeResponse], split: Split) -> None:
    """Assert that a parent is not split when rows are used as a parent fold."""

    train_parents = set(split.train_parent_ids)
    test_parents = set(split.test_parent_ids)
    overlap = train_parents & test_parents
    if overlap:
        raise AssertionError(f"parent leakage across split: {sorted(overlap)}")


def account_calls(selected_items: Sequence[str], *, family: str) -> int:
    """Count all model calls, including every CF triplet branch."""

    multiplier = {"ordinary": 1, "cf": 3}.get(family)
    if multiplier is None:
        raise ValueError(f"unknown family {family!r}")
    return len(selected_items) * multiplier


def _training_item_scores(rows: Sequence[ProbeResponse], family: str) -> dict[str, float]:
    """Score items using only training responses and training outcomes."""

    by_item: dict[str, dict[str, list[float]]] = {}
    for row in rows:
        by_item.setdefault(row.item_id, {}).setdefault(row.branch, []).append(row.probe_value)
    scores: dict[str, float] = {}
    for item, branches in by_item.items():
        if family == "ordinary":
            values = branches.get("base", [])
            scores[item] = mean(values) if values else float("-inf")
        elif family == "cf":
            base = branches.get("base", [])
            causal = branches.get("causal", [])
            control = branches.get("control", [])
            if base and causal and control:
                scores[item] = mean(causal) - mean(base) - 0.1 * abs(mean(control) - mean(base))
            else:
                scores[item] = float("-inf")
        else:
            raise ValueError(f"unknown family {family!r}")
    return scores


def select_items(
    rows: Sequence[ProbeResponse],
    *,
    training_model_groups: Sequence[str],
    method: str,
    family: str,
    budget_calls: int,
    seed: int = 0,
) -> Selection:
    """Select ordinary items or CF groups using training rows only."""

    if method not in {"RAND", "SELECT"}:
        raise ValueError("method must be RAND or SELECT")
    if budget_calls < 0:
        raise ValueError("budget_calls must be non-negative")
    train_groups = set(training_model_groups)
    training_rows = _group_rows(rows, train_groups)
    if not training_rows:
        raise ValueError("selector has no training rows")
    available = sorted({row.item_id for row in training_rows})
    per_item = 1 if family == "ordinary" else 3
    n_items = budget_calls // per_item
    if n_items < 1:
        raise ValueError("budget is smaller than one item for the requested family")
    if method == "RAND":
        rng = random.Random(seed)
        ordered = list(available)
        rng.shuffle(ordered)
        selected = tuple(sorted(ordered[: min(n_items, len(ordered))]))
    else:
        scores = _training_item_scores(training_rows, family)
        selected = tuple(
            sorted(available, key=lambda item: (-scores.get(item, float("-inf")), item))[: min(n_items, len(available))]
        )
    calls = account_calls(selected, family=family)
    if calls > budget_calls:
        raise AssertionError("selector exceeded call budget")
    return Selection(
        method=method,
        family=family,
        selected_items=selected,
        calls=calls,
        budget_calls=budget_calls,
        selector_training_row_ids=tuple(sorted(row_id(row) for row in training_rows)),
        selector_training_model_groups=tuple(sorted(train_groups)),
    )


def _feature(rows: Sequence[ProbeResponse], selected: Selection, model_group: str) -> float:
    subset = [row for row in rows if row.model_group == model_group and row.item_id in selected.selected_items]
    if selected.family == "ordinary":
        values = [row.probe_value for row in subset if row.branch == "base"]
    else:
        by_item: dict[str, dict[str, float]] = {}
        for row in subset:
            by_item.setdefault(row.item_id, {})[row.branch] = row.probe_value
        values = [branches["causal"] - branches["base"] for branches in by_item.values() if {"base", "causal", "control"}.issubset(branches)]
    return mean(values) if values else 0.0


def _fit_linear(train_features: Sequence[float], train_targets: Sequence[float]) -> tuple[float, float]:
    if len(train_features) != len(train_targets) or not train_features:
        raise ValueError("training feature/target vectors are empty or unequal")
    xbar, ybar = mean(train_features), mean(train_targets)
    denom = sum((value - xbar) ** 2 for value in train_features)
    slope = sum((x - xbar) * (y - ybar) for x, y in zip(train_features, train_targets)) / denom if denom else 0.0
    return ybar - slope * xbar, slope


def run_oof(
    rows: Sequence[ProbeResponse],
    splits: Sequence[Split],
    *,
    method: str,
    family: str,
    budget_calls: int,
    seed: int = 0,
    fixture: bool = True,
) -> list[dict[str, object]]:
    """Generate OOF predictions with explicit selector provenance."""

    outcomes = {row.model_group: row.external_outcome for row in rows}
    output: list[dict[str, object]] = []
    for split_index, split in enumerate(splits):
        selection = select_items(
            rows,
            training_model_groups=split.train_model_groups,
            method=method,
            family=family,
            budget_calls=budget_calls,
            seed=seed + split_index,
        )
        train_features = [_feature(rows, selection, group) for group in split.train_model_groups]
        train_targets = [outcomes[group] for group in split.train_model_groups]
        intercept, slope = _fit_linear(train_features, train_targets)
        for group in split.test_model_groups:
            feature = _feature(rows, selection, group)
            prediction = intercept + slope * feature
            actual = outcomes[group]
            output.append(
                {
                    "pipeline_version": PIPELINE_VERSION,
                    "split_id": split.split_id,
                    "model_group": group,
                    "method": f"{family.upper()}-{method}",
                    "family": family,
                    "selected_items": list(selection.selected_items),
                    "calls": selection.calls,
                    "budget_calls": selection.budget_calls,
                    "prediction": prediction,
                    "actual": actual,
                    "heldout_mae": abs(prediction - actual),
                    "fixture": fixture,
                    "selector_training_model_groups": list(selection.selector_training_model_groups),
                    "selector_training_row_ids": list(selection.selector_training_row_ids),
                    "test_model_group": group,
                    "provenance": dict(split.provenance),
                }
            )
    return output


def train_mean(rows: Sequence[ProbeResponse], splits: Sequence[Split], *, fixture: bool = True) -> list[dict[str, object]]:
    outcomes = {row.model_group: row.external_outcome for row in rows}
    output: list[dict[str, object]] = []
    for split in splits:
        estimate = mean(outcomes[group] for group in split.train_model_groups)
        for group in split.test_model_groups:
            output.append({
                "pipeline_version": PIPELINE_VERSION,
                "split_id": split.split_id,
                "model_group": group,
                "method": "TRAIN-MEAN",
                "family": "none",
                "selected_items": [],
                "calls": 0,
                "budget_calls": 0,
                "prediction": estimate,
                "actual": outcomes[group],
                "heldout_mae": abs(estimate - outcomes[group]),
                "fixture": fixture,
                "selector_training_model_groups": list(split.train_model_groups),
                "selector_training_row_ids": list(split.selector_training_row_ids),
                "test_model_group": group,
                "provenance": dict(split.provenance),
            })
    return output


def write_oof(path: str | Path, rows: Sequence[Mapping[str, object]]) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(dict(row), ensure_ascii=False, sort_keys=True) + "\n")


def write_real_report(path: str | Path, rows: Sequence[Mapping[str, object]]) -> None:
    if any(bool(row.get("fixture")) for row in rows):
        raise ValueError("fixture/synthetic rows cannot enter a real C-PRED/C-INC report")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["split_id", "model_group", "method", "heldout_mae"])
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key) for key in writer.fieldnames})
