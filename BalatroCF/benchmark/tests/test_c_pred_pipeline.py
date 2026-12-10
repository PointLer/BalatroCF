import pytest

from balatro_cf.c_pred_pipeline import (
    ProbeResponse,
    account_calls,
    assert_parent_group_separation,
    make_model_group_splits,
    make_parent_splits,
    run_oof,
    select_items,
    train_mean,
    write_real_report,
)


def _rows() -> list[ProbeResponse]:
    rows: list[ProbeResponse] = []
    outcomes = {"m1": 0.2, "m2": 0.5, "m3": 0.8}
    for model_group, outcome in outcomes.items():
        for item_index in range(3):
            item = f"I{item_index}"
            rows.append(ProbeResponse(model_group, model_group, "P0", item, "ordinary", "base", outcome + item_index * 0.01, outcome))
            rows.append(ProbeResponse(model_group, model_group, "P0", item, "cf", "base", outcome, outcome))
            rows.append(ProbeResponse(model_group, model_group, "P0", item, "cf", "causal", outcome + 0.1, outcome))
            rows.append(ProbeResponse(model_group, model_group, "P0", item, "cf", "control", outcome, outcome))
    # A test-only item must never be selected from the training fold.
    rows.extend([
        ProbeResponse("m3", "m3", "P-test", "TEST_ONLY", "ordinary", "base", 99.0, 0.8),
        ProbeResponse("m3", "m3", "P-test", "TEST_ONLY", "cf", "base", 99.0, 0.8),
        ProbeResponse("m3", "m3", "P-test", "P-test", "cf", "causal", 100.0, 0.8),
        ProbeResponse("m3", "m3", "P-test", "TEST_ONLY", "cf", "control", 99.0, 0.8),
    ])
    return rows


def test_parent_branches_stay_together():
    rows = _rows()
    split = make_parent_splits(rows, test_parent_ids=["P-test"])
    assert_parent_group_separation(rows, split)
    assert set(split.train_parent_ids).isdisjoint(split.test_parent_ids)


def test_base_model_group_holdout_has_no_group_overlap():
    rows = _rows()
    split = make_model_group_splits(rows, test_groups=["m3"])
    assert set(split.train_model_groups).isdisjoint(split.test_model_groups)
    assert "m3" not in split.train_model_groups


def test_selector_cannot_read_test_fold_response():
    rows = _rows()
    selection = select_items(rows, training_model_groups=["m1", "m2"], method="SELECT", family="ordinary", budget_calls=2)
    assert "TEST_ONLY" not in selection.selected_items
    assert all(":m3:" not in row_id for row_id in selection.selector_training_row_ids)


def test_cf_triplet_calls_all_counted():
    assert account_calls(["I0", "I1"], family="ordinary") == 2
    assert account_calls(["I0", "I1"], family="cf") == 6


def test_ordinary_and_cf_selectors_use_same_training_information():
    rows = _rows()
    ordinary = select_items(rows, training_model_groups=["m1", "m2"], method="SELECT", family="ordinary", budget_calls=2)
    cf = select_items(rows, training_model_groups=["m1", "m2"], method="SELECT", family="cf", budget_calls=6)
    assert ordinary.selector_training_model_groups == cf.selector_training_model_groups == ("m1", "m2")
    assert all(":m3:" not in row_id for row_id in ordinary.selector_training_row_ids + cf.selector_training_row_ids)


def test_oof_and_train_mean_are_fixture_only_and_real_report_rejects_fixture(tmp_path):
    rows = _rows()
    split = make_model_group_splits(rows, test_groups=["m3"])
    oof = run_oof(rows, [split], method="SELECT", family="cf", budget_calls=6, fixture=True)
    baseline = train_mean(rows, [split], fixture=True)
    assert oof and baseline
    assert all(row["fixture"] for row in oof + baseline)
    with pytest.raises(ValueError, match="fixture"):
        write_real_report(tmp_path / "real.csv", oof)

