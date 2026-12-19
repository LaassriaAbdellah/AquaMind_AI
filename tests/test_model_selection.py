"""Essential selection safeguards; every observation here is SCÉNARIO FICTIF."""

import hashlib
import json

import numpy as np
import pandas as pd
import pytest

from aquamind.config import PROJECT_ROOT
from aquamind.features.supervised import FEATURES, TARGET
from aquamind.models.selection import (
    compare_candidates, fit_monthly_climatology, persistence, predict_climatology,
    read_development_split, regression_scores, run_selection, select_candidate,
)


def fictional_frame(start, periods):
    dates = pd.date_range(start, periods=periods, freq="MS")
    i = np.arange(periods, dtype=float)
    frame = pd.DataFrame({name: np.sin(i / (j + 1)) + j for j, name in enumerate(FEATURES)})
    frame[TARGET] = .5 * frame.spi3_t + .1 * np.cos(i)
    frame["target_month"] = dates.strftime("%Y-%m-%d")
    feature = dates - pd.DateOffset(months=1)
    frame["feature_max_date"] = (feature + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d")
    frame["nominal_issue_date"] = frame.feature_max_date
    return frame


def test_persistence_and_training_only_monthly_climatology():
    train, validation = fictional_frame("2011-01-01", 24), fictional_frame("2019-01-01", 12)
    np.testing.assert_array_equal(persistence(validation), validation.spi3_t)
    means = fit_monthly_climatology(train)
    expected_january = train.loc[train.target_month.str[5:7].eq("01"), TARGET].mean()
    assert means[1] == pytest.approx(expected_january)
    validation[TARGET] = 1e9
    assert predict_climatology(validation, means)[0] == pytest.approx(expected_january)


def test_metrics_known_arithmetic_and_invalid_vectors():
    result = regression_scores([0., 2.], [0., 0.])
    assert result["mae"] == 1.
    assert result["rmse"] == pytest.approx(np.sqrt(2))
    with pytest.raises(ValueError):
        regression_scores([np.nan], [0.])


def test_scaler_and_fitted_parameters_do_not_learn_from_validation():
    train, validation = fictional_frame("2011-01-01", 24), fictional_frame("2019-01-01", 12)
    _, _, before = compare_candidates(train, validation, [10.])
    changed = validation.copy()
    changed[FEATURES + [TARGET]] = 1e6
    _, _, after = compare_candidates(train, changed, [10.])
    assert before == after
    fitted = before["ridge"]["ridge_alpha_10"]
    np.testing.assert_allclose(fitted["scaler_mean"], train[FEATURES].mean())
    assert fitted["scaler_n_seen"] == 24


def test_selection_can_retain_baseline_and_break_ties_conservatively():
    metrics = pd.DataFrame([
        dict(model_id="persistence", family="persistence", alpha=np.nan, validation_mae=.5, validation_rmse=.7),
        dict(model_id="ridge_alpha_1", family="ridge", alpha=1., validation_mae=.6, validation_rmse=.8),
        dict(model_id="ridge_alpha_100", family="ridge", alpha=100., validation_mae=.6, validation_rmse=.8),
    ])
    assert select_candidate(metrics) == "persistence"
    metrics.loc[metrics.family.eq("ridge"), ["validation_mae", "validation_rmse"]] = [.4, .6]
    assert select_candidate(metrics) == "ridge_alpha_100"


def test_full_runner_never_parses_test_or_global_table(tmp_path, monkeypatch):
    # SCÉNARIO FICTIF: an intentionally non-CSV test sentinel proves no test parsing.
    for name in ("docs", "configs", "data/processed", "src/aquamind/features"):
        (tmp_path / name).mkdir(parents=True)
    code = (PROJECT_ROOT / "src/aquamind/features/supervised.py").read_bytes()
    (tmp_path / "src/aquamind/features/supervised.py").write_bytes(code)
    (tmp_path / "configs/training.json").write_bytes((PROJECT_ROOT / "configs/training.json").read_bytes())
    manifest = dict(dataset_version="fictional", recipe=dict(features=FEATURES,
                    feature_code_sha256=hashlib.sha256(code.replace(b"\r\n", b"\n")).hexdigest(),
                    splits={"train": dict(start="2011-01-01", end="2018-12-01"),
                            "validation": dict(start="2019-01-01", end="2021-12-01")}), outputs={})
    for name, start, periods in [("train", "2011-01-01", 24), ("validation", "2019-01-01", 12)]:
        frame = fictional_frame(start, periods)
        frame["split"] = name
        path = tmp_path / f"data/processed/supervised_{name}.csv"
        frame.to_csv(path, index=False)
        manifest["outputs"][name] = dict(path=path.relative_to(tmp_path).as_posix(), sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    test_path = tmp_path / "data/processed/supervised_test.csv"
    test_path.write_bytes(b"SCENARIO FICTIF - DO NOT PARSE TEST")
    original = test_path.read_bytes()
    manifest["outputs"]["test"] = dict(path=test_path.relative_to(tmp_path).as_posix(), sha256=hashlib.sha256(original).hexdigest())
    (tmp_path / "docs/m03_01_dataset_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    read_csv = pd.read_csv
    reads = []

    def guarded(path, *args, **kwargs):
        assert path.name in ("supervised_train.csv", "supervised_validation.csv")
        reads.append(path.name)
        return read_csv(path, *args, **kwargs)

    monkeypatch.setattr(pd, "read_csv", guarded)
    result = run_selection(tmp_path)
    assert reads == ["supervised_train.csv", "supervised_validation.csv"]
    assert result["test_labels_loaded"] is False and result["test_evaluation_count"] == 0
    assert test_path.read_bytes() == original
    with pytest.raises(ValueError, match="only permits"):
        read_development_split(tmp_path, "test", manifest)
