from __future__ import annotations

from pathlib import Path
from typing import Sequence

from .canonical import state_hash
from .rpc import BalatroBotClient
from .schemas import ActionSpec, GameCase


def capture_shop_case(
    client: BalatroBotClient,
    *,
    case_id: str,
    pair_id: str,
    seed: str,
    ante: int,
    round_number: int,
    checkpoint_path: str | Path,
    legal_actions: Sequence[ActionSpec],
    split: str = "exploratory",
) -> GameCase:
    """Capture current raw state and checkpoint; rollout values are filled later."""

    state = client.gamestate()
    state_name = str(state.get("state", state.get("game_state", ""))).upper()
    if state_name and state_name != "SHOP":
        raise ValueError(f"capture requires SHOP state, got {state_name}")
    checkpoint = Path(checkpoint_path).resolve()
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    client.save(checkpoint)
    case = GameCase(
        case_id=case_id,
        pair_id=pair_id,
        variant="base",
        checkpoint_hash=state_hash(state),
        seed=seed,
        ante=ante,
        round=round_number,
        state_before=state,
        legal_actions=list(legal_actions),
        intervention_type="none",
        intervention_delta={},
        reference_action_values={},
        expected_direction="baseline",
        tags=["shop", "captured"],
        split=split,
        ambiguity_flag=True,
        checkpoint_path=str(checkpoint),
        provenance={"source": "live_balatrobot_capture"},
    )
    case.validate(require_reference=False)
    return case
