"""Essential labels, missingness and review checks; all fixtures are fictitious."""

import copy

import numpy as np
import pandas as pd
import pytest

from aquamind.features.drought import build_drought_monthly, classify_spi, read_drought_monthly
from aquamind.features.spi import ALGORITHM_VERSION, transform_spi3


def test_unrounded_class_boundaries_and_missing():
    # SCÉNARIO FICTIF: numerical boundaries, never climate observations.
    scores = pd.Series([-5., -2., -1.999999, -1.5, -1.499999, -1., -.999999,
                        0., .999999, 1., 1.499999, 1.5, 1.999999, 2., 5.32, np.nan])
    result = classify_spi(scores)
    assert result.iloc[:-1].tolist() == [
        "extremely_dry", "extremely_dry", "severely_dry", "severely_dry",
        "moderately_dry", "moderately_dry", "near_normal", "near_normal", "near_normal",
        "moderately_wet", "moderately_wet", "very_wet", "very_wet", "extremely_wet", "extremely_wet"]
    assert pd.isna(result.iloc[-1])
    with pytest.raises(ValueError, match="Infinite"):
        classify_spi(pd.Series([np.inf]))


def fictitious_inputs():
    # SCÉNARIO FICTIF: an explicit missing month and a reviewed event.
    monthly = pd.DataFrame({"grid_id": "fictional_grid", "month": pd.date_range("2023-01-01", periods=9, freq="MS").strftime("%Y-%m-%d"),
                            "rain_mm": 1., "rain_coverage": 1., "rain_quality_flag": "ok",
                            "source_id": "fictional_source", "time_standard": "LST"})
    monthly = monthly.loc[monthly.month.ne("2023-03-01")].reset_index(drop=True)
    calibration = dict(grid_id="fictional_grid", algorithm_version=ALGORITHM_VERSION,
                       window_months=3, epsilon=1e-10, reference_start="1981-01-01", reference_end="2010-12-01",
                       calibration_id="fictional_calibration", parameters={str(m): dict(status="ok", shape=1., scale=1., zero_probability=0., n_valid=30) for m in range(1, 13)})
    diagnostics = pd.DataFrame({"calendar_month": range(1, 13), "ad_bootstrap_p": 1.,
                                "reference_min_mm": 0., "reference_max_mm": 100.})
    return monthly, calibration, diagnostics


def test_missing_propagation_review_windows_and_unchanged_scores():
    monthly, calibration, diagnostics = fictitious_inputs()
    before = monthly.copy(deep=True)
    frozen = copy.deepcopy(calibration)
    diagnostics.loc[diagnostics.calendar_month.eq(2), "ad_bootstrap_p"] = .02
    result = build_drought_monthly(monthly, calibration, diagnostics, ("2023-06-27",))
    prior = transform_spi3(monthly, calibration)
    pd.testing.assert_series_equal(result.spi3, prior.spi3)
    pd.testing.assert_frame_equal(monthly, before)
    assert calibration == frozen
    assert result.loc[result.spi3.isna(), "month"].tolist() == [f"2023-{m:02d}-01" for m in range(1, 6)]
    missing = result.spi3.isna()
    assert result.loc[missing, "spi_class"].isna().all()
    assert result.loc[missing, "is_drought"].isna().all()
    assert result.loc[missing, "quality_flag"].eq("missing").all()
    # An explicit calendar gap must not turn into zero rainfall.
    assert result.loc[result.month.eq("2023-03-01"), "rain_mm"].isna().all()
    assert result.loc[result.reviewed_event_in_window, "month"].tolist() == ["2023-06-01", "2023-07-01", "2023-08-01"]
    assert result.loc[result.reviewed_event_in_window, "quality_flag"].eq("suspect").all()
    assert result.loc[result.reviewed_event_in_window, "independent_confirmation_required"].all()
    assert not result.loc[result.month.eq("2023-09-01"), "independent_confirmation_required"].any()
    calibration["parameters"]["6"]["status"] = "insufficient_reference"
    unavailable = build_drought_monthly(monthly, calibration, diagnostics)
    june = unavailable.loc[unavailable.month.eq("2023-06-01")].iloc[0]
    assert pd.isna(june.spi3) and pd.isna(june.spi_class) and pd.isna(june.is_drought)
    assert june.quality_flag == "missing" and "insufficient_reference" in june.quality_notes


def test_csv_preserves_nullable_boolean_labels_and_notes(tmp_path):
    monthly, calibration, diagnostics = fictitious_inputs()
    result = build_drought_monthly(monthly, calibration, diagnostics)
    path = tmp_path / "fictitious.csv"
    result.to_csv(path, index=False)
    reread = read_drought_monthly(path)
    pd.testing.assert_frame_equal(result, reread, check_dtype=False)
    assert reread.is_drought.isna().sum() == 5
    assert not reread.loc[reread.spi3.notna(), "is_drought"].any()


def test_outside_reference_is_reviewed_without_changing_score_or_label():
    monthly, calibration, diagnostics = fictitious_inputs()
    diagnostics["reference_max_mm"] = 2.
    result = build_drought_monthly(monthly, calibration, diagnostics)
    finite = result.spi3.notna()
    assert result.loc[finite, "outside_reference_range"].all()
    assert result.loc[finite, "independent_confirmation_required"].all()
    assert result.loc[finite, "quality_flag"].eq("suspect").all()
    assert result.loc[finite, "spi_class"].eq("very_wet").all()
    pd.testing.assert_series_equal(result.spi3, transform_spi3(monthly, calibration).spi3)
