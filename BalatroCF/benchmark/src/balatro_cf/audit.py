from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Sequence

from .canonical import state_hash
from .schemas import GameCase


def audit_dataset(cases: Sequence[GameCase]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    pairs: dict[str, dict[str, GameCase]] = defaultdict(dict)
    seed_splits: dict[str, set[str]] = defaultdict(set)
    for case in cases:
        if case.variant in pairs[case.pair_id]:
            errors.append(
                f"{case.pair_id}: duplicate variant {case.variant}"
            )
        pairs[case.pair_id][case.variant] = case
        seed_splits[case.seed].add(case.split)
        if case.ambiguity_flag and case.split != "exploratory":
            warnings.append(
                f"{case.case_id}: ambiguity_flag is true outside exploratory split"
            )

    for seed, splits in sorted(seed_splits.items()):
        publication_splits = splits & {"dev", "test"}
        if len(publication_splits) > 1:
            errors.append(f"seed leakage: {seed} appears in {sorted(splits)}")

    expected = {"base", "causal", "control"}
    for pair_id, variants in sorted(pairs.items()):
        missing = expected - set(variants)
        extra = set(variants) - expected
        if missing or extra:
            errors.append(
                f"{pair_id}: incomplete triplet; missing={sorted(missing)}, extra={sorted(extra)}"
            )
            continue
        base, causal, control = (
            variants["base"],
            variants["causal"],
            variants["control"],
        )
        if len({base.seed, causal.seed, control.seed}) != 1:
            errors.append(f"{pair_id}: triplet uses different seeds")
        if len({base.split, causal.split, control.split}) != 1:
            errors.append(f"{pair_id}: triplet crosses dataset splits")
        if state_hash(base.state_before) != state_hash(control.state_before):
            errors.append(f"{pair_id}: control changes canonical game state")
        if base.checkpoint_hash != control.checkpoint_hash:
            errors.append(f"{pair_id}: base/control checkpoint hashes differ")
        if base.expected_direction != "baseline":
            errors.append(f"{base.case_id}: base direction must be baseline")
        if causal.expected_direction != "flip":
            errors.append(f"{causal.case_id}: causal direction must be flip")
        if control.expected_direction != "invariant":
            errors.append(f"{control.case_id}: control direction must be invariant")
        base_best = max(
            base.reference_action_values, key=base.reference_action_values.get
        )
        causal_best = max(
            causal.reference_action_values, key=causal.reference_action_values.get
        )
        if base_best == causal_best and not causal.ambiguity_flag:
            errors.append(f"{pair_id}: causal case does not flip reference best action")

    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "counts": {
            "cases": len(cases),
            "pairs": len(pairs),
            "seeds": len(seed_splits),
            "variants": dict(sorted(Counter(case.variant for case in cases).items())),
            "splits": dict(sorted(Counter(case.split for case in cases).items())),
        },
    }
