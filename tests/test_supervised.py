"""Essential supervised-dataset checks; all fixtures are SCÉNARIO FICTIF."""

import numpy as np
import pandas as pd
import pytest

from aquamind.config import load_config
from aquamind.features.supervised import (
    FEATURES, TARGET, build_supervised, calendar_input, export_unchanged,
    fit_rain_reference, validate_temporal_rows,
)


def fictitious_input():
    dates = pd.date_range("1981-01-01", "2024-12-01", freq="MS")
    i = np.arange(len(dates))
    rain = pd.Series(5. + (i % 12) + (i // 12) * .1)
    frame = pd.DataFrame({"grid_id": "fictional_grid", "month": dates.strftime("%Y-%m-%d"),
                          "rain_mm": rain, "rain_3m_mm": rain.rolling(3, min_periods=3).sum(),
                          "spi3": np.cos(i / 8.), "quality_flag": "suspect"})
    frame.loc[:1, "spi3"] = np.nan
    return frame


def prepare(frame):
    reference = fit_rain_reference(calendar_input(frame), "1981-01-01", "2010-12-01")
    return build_supervised(frame, reference, load_config()["splits"])


def test_alignment_target_splits_and_explicit_feature_allowlist():
    source = fictitious_input()
    before = source.copy(deep=True)
    result = prepare(source)
    validate_temporal_rows(result)
    pd.testing.assert_frame_equal(source, before)
    first = result.loc[result.target_month.eq("2011-01-01")].iloc[0]
    december = source.loc[source.month.eq("2010-12-01")].iloc[0]
    january = source.loc[source.month.eq("2011-01-01")].iloc[0]
    assert first.feature_month == "2010-12-01" and first.nominal_issue_date == "2010-12-31"
    assert first.spi3_t == december.spi3 and first[TARGET] == january.spi3
    assert first.rain_mm_t_minus1 == source.loc[source.month.eq("2010-11-01"), "rain_mm"].iloc[0]
    assert first.target_month_sin == pytest.approx(0.) and first.target_month_cos == pytest.approx(1.)
    assert result.loc[result.eligible].groupby("split").size().to_dict() == {"test": 36, "train": 96, "validation": 36}
    assert result.loc[result.target_month.eq("2019-01-01"), "split"].iloc[0] == "validation"
    assert result.loc[result.target_month.eq("2022-01-01"), "split"].iloc[0] == "test"
    assert result.loc[result.target_month.eq("2025-01-01"), TARGET].isna().all()
    assert len(FEATURES) == 10 and TARGET not in FEATURES
    assert not {"quality_flag", "target_is_drought", "split", "eligible", "actual_issue_date"}.intersection(FEATURES)


def test_future_mutations_leave_reference_and_historical_features_unchanged():
    source = fictitious_input()
    before = prepare(source)
    future = source.copy()
    future.loc[future.month.gt("2021-12-01"), ["rain_mm", "rain_3m_mm", "spi3"]] = 1e9
    future["quality_flag"] = "ok"  # Review flags must not filter examples or change X.
    after = prepare(future)
    known = before.feature_month.le("2021-12-01")
    pd.testing.assert_frame_equal(before.loc[known, FEATURES], after.loc[known, FEATURES])
    known_targets = before.target_month.le("2021-12-01")
    pd.testing.assert_series_equal(before.loc[known_targets, TARGET], after.loc[known_targets, TARGET])
    ref1 = fit_rain_reference(calendar_input(source), "1981-01-01", "2010-12-01")
    ref2 = fit_rain_reference(calendar_input(future), "1981-01-01", "2010-12-01")
    pd.testing.assert_frame_equal(ref1, ref2)


def test_calendar_gap_and_missing_values_cannot_shift_target_or_be_imputed():
    source = fictitious_input()
    source = source.loc[source.month.ne("2020-03-01")].reset_index(drop=True)
    result = prepare(source)
    march_target = result.loc[result.target_month.eq("2020-03-01")].iloc[0]
    assert pd.isna(march_target[TARGET]) and not march_target.eligible
    assert "missing_target" in march_target.exclusion_reason
    april_feature = result.loc[result.feature_month.eq("2020-04-01")].iloc[0]
    assert pd.isna(april_feature.spi3_t_minus1) and pd.isna(april_feature.rain_mm_t_minus1)
    assert not april_feature.eligible and "missing_features" in april_feature.exclusion_reason
    assert result.loc[result.feature_month.eq("1981-01-01"), "spi3_t"].isna().all()


def test_invalid_time_relation_and_duplicate_input_are_rejected():
    source = fictitious_input()
    result = prepare(source)
    result.loc[0, "nominal_issue_date"] = "2025-01-01"
    with pytest.raises(ValueError, match="chronology"):
        validate_temporal_rows(result)
    with pytest.raises(ValueError, match="unique ISO"):
        prepare(pd.concat([source, source.iloc[:1]], ignore_index=True))


def test_sealed_output_reuses_identical_bytes_and_refuses_changes(tmp_path):
    path = tmp_path / "fictional_test.csv"
    first = pd.DataFrame({"target_spi3": [1., np.nan]})
    digest = export_unchanged(path, first)
    assert export_unchanged(path, first) == digest
    original = path.read_bytes()
    with pytest.raises(ValueError, match="sealed output differs"):
        export_unchanged(path, pd.DataFrame({"target_spi3": [99.]}))
    assert path.read_bytes() == original
