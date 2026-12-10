from __future__ import annotations

import csv
import json
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = RUN.parents[1]
D4 = ROOT / "outputs" / "run_20260926_202100_d4"
AUDIT = D4 / "D4_RELATIONAL_AUDIT_12.csv"
OUTCOMES = D4 / "reference_v2_outcomes.jsonl"
VALUES = D4 / "D4_REFERENCE12_VALUES.jsonl"
TRACE_DIR = D4 / "reference_traces"
OUT_CSV = RUN / "diagnosis" / "D5_ACTION_VALUE_AUDIT.csv"
OUT_SUMMARY = RUN / "diagnosis" / "D5_DIAGNOSIS_SUMMARY.json"


def read_rows(path: Path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_jsonl(path: Path):
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def trace_summary(path: Path, action_key: str):
    rows = load_jsonl(path)
    action, arg_text = action_key.split(":", 1)
    args = json.loads(arg_text)
    action_row = None
    for row in rows:
        if row.get("method") == action and row.get("params") == args:
            action_row = row
            break
    states = []
    for row in rows:
        response = row.get("response")
        if isinstance(response, dict):
            state = response.get("state")
            if state is not None:
                states.append(
                    {
                        "method": row.get("method"),
                        "state": state,
                        "money": response.get("money"),
                        "round_chips": (response.get("round") or {}).get("chips"),
                        "round_hands_left": (response.get("round") or {}).get("hands_left"),
                        "round_discards_left": (response.get("round") or {}).get("discards_left"),
                        "ante_num": response.get("ante_num"),
                        "won": response.get("won"),
                    }
                )
    first = states[0] if states else {}
    after_action = None
    if action_row and isinstance(action_row.get("response"), dict):
        response = action_row["response"]
        after_action = {
            "state": response.get("state"),
            "money": response.get("money"),
            "round_chips": (response.get("round") or {}).get("chips"),
            "round_hands_left": (response.get("round") or {}).get("hands_left"),
            "round_discards_left": (response.get("round") or {}).get("discards_left"),
            "ante_num": response.get("ante_num"),
            "won": response.get("won"),
        }
    last = states[-1] if states else {}
    return {
        "trace_path": str(path),
        "trace_rows": len(rows),
        "first_state": first,
        "after_action": after_action,
        "terminal_state": last,
        "state_sequence_tail": states[-8:],
        "errors": [r.get("error") for r in rows if r.get("error")],
    }


def find_trace(pair: str, variant: str, action_key: str) -> Path | None:
    """Find the D4 trace, or the original D2 trace cited by D4 provenance."""
    candidates = list((D4 / "reference_traces").glob(f"{pair}-{variant}_*_deterministic.jsonl"))
    candidates += list((ROOT / "outputs" / "c_pilot_01" / "run_20260922_224757_d2" / "reference_traces").glob(f"{pair}-{variant}_*_deterministic.jsonl"))
    for path in candidates:
        rows = load_jsonl(path)
        for row in rows:
            if row.get("method") == action_key.split(":", 1)[0] and row.get("params") == json.loads(action_key.split(":", 1)[1]):
                return path
    return None


def main():
    outcomes = load_jsonl(OUTCOMES)
    outcome_by_key = {(r["case_id"], r["action_key"]): r for r in outcomes}
    values = load_jsonl(VALUES)
    value_by_key = {
        (r["case_id"], action_key): estimate
        for r in values
        for action_key, estimate in r["estimates"].items()
    }
    audit_rows = read_rows(AUDIT)
    out = []
    for audit in audit_rows:
        pair = audit.get("group_id") or audit.get("\ufeffgroup_id")
        action_groups = json.loads(audit["action_rank_order_base"])
        actions = [a for group in action_groups for a in group]
        for action_key in actions:
            action = outcome_by_key.get((f"{pair}-base", action_key))
            causal = outcome_by_key.get((f"{pair}-causal", action_key))
            if action is None or causal is None:
                # Cached exact branches have aggregate estimates in D4, while
                # their original D2 per-RPC traces remain available by provenance.
                be = value_by_key[(f"{pair}-base", action_key)]
                ce = value_by_key[(f"{pair}-causal", action_key)]
                action = {
                    "value": be["mean_value"],
                    "normalized_economy": None,
                    "cleared_two_blinds": None,
                    "terminal_chip_ratio": None,
                    "trace": "",
                }
                causal = {
                    "value": ce["mean_value"],
                    "normalized_economy": None,
                    "cleared_two_blinds": None,
                    "terminal_chip_ratio": None,
                    "trace": "",
                }
                base_trace = find_trace(pair, "base", action_key)
                causal_trace = find_trace(pair, "causal", action_key)
                if base_trace and causal_trace:
                    action["trace"] = str(base_trace.relative_to(ROOT))
                    causal["trace"] = str(causal_trace.relative_to(ROOT))
                    b = trace_summary(base_trace, action_key)
                    c = trace_summary(causal_trace, action_key)
                    trace_status = "provenance_d2_trace"
                else:
                    b = {"after_action": {}, "terminal_state": {}, "errors": []}
                    c = {"after_action": {}, "terminal_state": {}, "errors": []}
                    trace_status = "cached_estimate_without_trace"
            # The reward code uses terminal money / 25 for normalized economy.
            # Reconstruct this audit field from the provenance trace when the
            # D4 row itself was a cached estimate.
            if action["normalized_economy"] is None:
                money = (b["terminal_state"] or {}).get("money")
                action["normalized_economy"] = max(0.0, min(1.0, float(money) / 25.0)) if money is not None else None
            if causal["normalized_economy"] is None:
                money = (c["terminal_state"] or {}).get("money")
                causal["normalized_economy"] = max(0.0, min(1.0, float(money) / 25.0)) if money is not None else None
            else:
                base_trace = D4 / action["trace"]
                causal_trace = D4 / causal["trace"]
                b = trace_summary(base_trace, action_key)
                c = trace_summary(causal_trace, action_key)
                trace_status = "live_trace"
            row = {
                "pair_id": pair,
                "action_key": action_key,
                "base_value": action["value"],
                "causal_value": causal["value"],
                "delta_value": causal["value"] - action["value"],
                "base_normalized_economy": action["normalized_economy"],
                "causal_normalized_economy": causal["normalized_economy"],
                "delta_normalized_economy": (causal["normalized_economy"] - action["normalized_economy"])
                if causal["normalized_economy"] is not None and action["normalized_economy"] is not None
                else None,
                "base_cleared_two_blinds": action["cleared_two_blinds"],
                "causal_cleared_two_blinds": causal["cleared_two_blinds"],
                "base_terminal_chip_ratio": action["terminal_chip_ratio"],
                "causal_terminal_chip_ratio": causal["terminal_chip_ratio"],
                "delta_terminal_chip_ratio": (causal["terminal_chip_ratio"] - action["terminal_chip_ratio"])
                if causal["terminal_chip_ratio"] is not None and action["terminal_chip_ratio"] is not None
                else None,
                "base_trace": action["trace"],
                "causal_trace": causal["trace"],
                "trace_status": trace_status,
                "base_action_money": (b["after_action"] or {}).get("money"),
                "causal_action_money": (c["after_action"] or {}).get("money"),
                "delta_action_money": ((c["after_action"] or {}).get("money") or 0) - ((b["after_action"] or {}).get("money") or 0),
                "base_terminal_money": (b["terminal_state"] or {}).get("money"),
                "causal_terminal_money": (c["terminal_state"] or {}).get("money"),
                "delta_terminal_money": ((c["terminal_state"] or {}).get("money") or 0) - ((b["terminal_state"] or {}).get("money") or 0),
                "base_terminal_state": (b["terminal_state"] or {}).get("state"),
                "causal_terminal_state": (c["terminal_state"] or {}).get("state"),
                "trace_error_base": ";".join(str(x) for x in b["errors"]),
                "trace_error_causal": ";".join(str(x) for x in c["errors"]),
            }
            delta = row["delta_value"]
            if abs(delta - 0.004) < 1e-9 and (row["delta_terminal_chip_ratio"] is None or abs(row["delta_terminal_chip_ratio"]) < 1e-9):
                row["mechanism_class"] = "COMMON_SHIFT"
                row["diagnostic_reason"] = "Only normalized terminal economy changed by +0.04, contributing +0.004 to value."
            elif (row["delta_terminal_chip_ratio"] is not None and abs(row["delta_terminal_chip_ratio"]) > 1e-9) or (
                row["base_cleared_two_blinds"] is not None
                and row["causal_cleared_two_blinds"] is not None
                and row["base_cleared_two_blinds"] != row["causal_cleared_two_blinds"]
            ):
                row["mechanism_class"] = "DOWNSTREAM_ECONOMIC_EFFECT"
                row["diagnostic_reason"] = "Chip ratio or clearance changed after the same action."
            elif abs(delta) > 1e-9:
                row["mechanism_class"] = "RELATIVE_SHIFT"
                row["diagnostic_reason"] = "Value changed without clearance/chip-ratio change; inspect post-action state."
            else:
                row["mechanism_class"] = "NO_VALUE_CHANGE"
                row["diagnostic_reason"] = "No base/causal value change."
            out.append(row)
    fields = list(out[0])
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(out)
    counts = {}
    for row in out:
        counts[row["mechanism_class"]] = counts.get(row["mechanism_class"], 0) + 1
    summary = {
        "d4_run": str(D4),
        "pairs": len(audit_rows),
        "action_rows": len(out),
        "mechanism_class_counts": counts,
        "pair_value_delta": {
            (p.get("group_id") or p.get("\ufeffgroup_id")): [r["delta_value"] for r in out if r["pair_id"] == (p.get("group_id") or p.get("\ufeffgroup_id"))]
            for p in audit_rows
        },
    }
    OUT_SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
