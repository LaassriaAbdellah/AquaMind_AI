"""Essential final-evaluation checks with SCÉNARIO FICTIF fixtures only."""

import numpy as np
import pandas as pd
import pytest

from aquamind.features.supervised import FEATURES, TARGET
from aquamind.models.evaluation import (diagnostic_scores, cached_predictions,
                                       predict_frozen_models, annotate_quality, analyze_predictions)


def test_bias_confusion_and_threshold_have_known_values():
    result = diagnostic_scores([-2., -1., 0., 1.], [-2., 0., -1., 2.])
    assert (result["tn"], result["fp"], result["fn"], result["tp"]) == (1, 1, 1, 1)
    assert result["mae"] == .75 and result["bias"] == .25
    assert result["rmse"] == pytest.approx(np.sqrt(.75))
    assert result["precision"] == result["recall"] == result["f1"] == .5


def test_undefined_scores_and_empty_subgroups_are_not_fabricated():
    result = diagnostic_scores([0., 1.], [0., .5])
    assert result["recall"] is None and result["precision"] is None and result["f1"] is None
    empty = diagnostic_scores([], [])
    assert empty["n"] == 0 and empty["mae"] is None and empty["recall"] is None
    missing = diagnostic_scores([-2.], [0.])
    assert missing["recall"] == 0 and missing["precision"] is None and missing["f1"] == 0


def test_prediction_cache_evaluates_once_and_rejects_changes(tmp_path):
    identity = {"alpha": 1., "test_sha256": "fictional"}
    calls = []

    def producer():
        calls.append(1)
        return pd.DataFrame({"predicted_spi3": [.1, -.2]})

    with pytest.raises(ValueError, match="explicit"):
        cached_predictions(tmp_path, identity)
    first, receipt = cached_predictions(tmp_path, identity, producer)
    second, again = cached_predictions(tmp_path, identity, producer)
    assert len(calls) == 1 and receipt == again and receipt["test_evaluation_count"] == 1
    pd.testing.assert_frame_equal(first, second)
    with pytest.raises(ValueError, match="differs"):
        cached_predictions(tmp_path, {"alpha": 100.}, producer)
    (tmp_path/"test_predictions.csv").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="differs"):
        cached_predictions(tmp_path, identity, producer)
    assert len(calls) == 1


def fictional_frame(start, periods):
    dates = pd.date_range(start, periods=periods, freq="MS")
    i = np.arange(periods)
    frame = pd.DataFrame({name: np.sin(i/(j+1)) + j for j, name in enumerate(FEATURES)})
    frame[TARGET] = .5 * frame.spi3_t
    frame["target_month"] = dates.strftime("%Y-%m-%d")
    feature = dates - pd.DateOffset(months=1)
    frame["feature_month"] = feature.strftime("%Y-%m-%d")
    frame["nominal_issue_date"] = (feature + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d")
    frame["grid_id"] = "fictional_grid"
    return frame


def test_test_labels_cannot_change_predictions_or_fit():
    train, test = fictional_frame("2011-01-01", 24), fictional_frame("2022-01-01", 12)
    first = predict_frozen_models(train, test)
    test[TARGET] = 1e6
    second = predict_frozen_models(train, test)
    pd.testing.assert_series_equal(first.predicted_spi3, second.predicted_spi3)
    assert second.observed_spi3.eq(1e6).all()


def test_quality_is_posthoc_and_error_contributions_partition_total():
    predictions = predict_frozen_models(fictional_frame("2011-01-01", 24), fictional_frame("2022-01-01", 12))
    dates = pd.date_range("2021-10-01", "2022-12-01", freq="MS")
    source = pd.DataFrame({"month": dates.strftime("%Y-%m-%d"), "quality_flag": "ok",
                           "independent_confirmation_required": False, "reviewed_event_in_window": False})
    source.loc[source.month.eq("2022-03-01"), "quality_flag"] = "suspect"
    source.loc[source.month.eq("2022-03-01"), "independent_confirmation_required"] = True
    annotated = annotate_quality(predictions, source)
    pd.testing.assert_series_equal(annotated.predicted_spi3, predictions.predicted_spi3)
    assert annotated.loc[annotated.target_month.eq("2022-03-01"), "target_confirmation_required"].all()
    metrics, groups, ledger = analyze_predictions(annotated)
    for name in metrics.model_id:
        partition = groups.loc[groups.model_id.eq(name) & groups.group.isin(["target_ok", "target_suspect"])]
        assert partition.n.sum() == 12
        assert partition.absolute_error_share.sum() == pytest.approx(1.)
        assert partition.squared_error_share.sum() == pytest.approx(1.)
    assert len(ledger) == 36
