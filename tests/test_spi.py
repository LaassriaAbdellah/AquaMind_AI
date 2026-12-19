"""Essential SPI implementation checks; all precipitation fixtures are fictitious."""

from copy import deepcopy
import json

import numpy as np
import pandas as pd
import pytest

from aquamind.features.spi import accumulate_rainfall, fit_spi3, transform_spi3


def reference_frame():
    # SCÉNARIO FICTIF, deterministic test data, never exported as observations.
    days = pd.date_range("1981-01-01", "2012-12-01", freq="MS")
    i = np.arange(len(days))
    return pd.DataFrame(dict(grid_id="test", month=days.strftime("%Y-%m-%d"),
                             rain_mm=5.0 + (i % 12) * .7 + ((i // 12) % 7) * 1.3))


def test_trailing_three_month_sum_calendar_gaps_and_incomplete_rain():
    frame = reference_frame().iloc[:8].copy()
    frame["rain_mm"] = np.arange(1, 9, dtype=float)
    frame["rain_coverage"] = 1.0
    frame.loc[4, "rain_coverage"] = .9
    frame = frame.drop(index=6)  # Missing July must not be skipped by rolling.
    before = frame.copy(deep=True)
    result = accumulate_rainfall(frame)
    pd.testing.assert_frame_equal(frame, before)
    assert result["rain_3m_mm"].iloc[:2].isna().all()
    assert result.loc[2, "rain_3m_mm"] == 6.0
    assert result.loc[3, "rain_3m_mm"] == 9.0
    assert result.loc[4:, "rain_3m_mm"].isna().all()


def test_reference_fit_and_historical_spi_invariant_to_future_observations():
    full = reference_frame()
    historical = full.loc[full["month"] <= "2010-12-01"].copy()
    calibration = fit_spi3(historical)
    changed_future = full.copy()
    changed_future.loc[changed_future["month"] > "2010-12-01", "rain_mm"] = 1e9
    assert fit_spi3(changed_future) == calibration
    short_spi = transform_spi3(historical, calibration)
    full_spi = transform_spi3(changed_future, calibration).iloc[:len(historical)].reset_index(drop=True)
    pd.testing.assert_frame_equal(short_spi, full_spi)
    assert calibration["parameters"]["1"]["n_valid"] == 29
    assert calibration["parameters"]["3"]["n_valid"] == 30
    restored = json.loads(json.dumps(calibration, allow_nan=False))
    pd.testing.assert_frame_equal(short_spi, transform_spi3(historical, restored))


@pytest.mark.parametrize("case", ["negative_rain", "duplicate_month", "invalid_month"])
def test_invalid_monthly_input_rejected(case):
    frame = reference_frame().iloc[:4].copy()
    if case == "negative_rain":
        frame.loc[0, "rain_mm"] = -1.0
    elif case == "duplicate_month":
        frame.loc[1, "month"] = frame.loc[0, "month"]
    else:
        frame.loc[0, "month"] = "1981-01-02"
    with pytest.raises(ValueError):
        accumulate_rainfall(frame)


@pytest.mark.parametrize("rain,status", [(0.0, "all_zero_reference"), (2.0, "constant_positive_reference")])
def test_degenerate_reference_returns_explicit_status_and_no_invented_score(rain, status):
    frame = reference_frame()
    frame["rain_mm"] = rain
    calibration = fit_spi3(frame)
    assert all(p["status"] == status for p in calibration["parameters"].values())
    assert transform_spi3(frame, calibration)["spi3"].isna().all()


@pytest.mark.parametrize("accumulation,expected", [(0.0, -.6744897501960817), (-2 * np.log(2 / 3), 0.0)])
def test_known_gamma_exponential_zero_mass_and_normal_transform(accumulation, expected):
    calibration = fit_spi3(reference_frame())
    calibration = deepcopy(calibration)
    calibration["parameters"]["3"].update(shape=1.0, scale=2.0, zero_probability=.25, status="ok")
    frame = reference_frame().iloc[:3].copy()
    frame["rain_mm"] = [0.0, 0.0, accumulation]
    result = transform_spi3(frame, calibration)
    assert result.loc[2, "spi3"] == pytest.approx(expected, abs=1e-12)


def test_extreme_zero_without_reference_zeros_is_finite_and_clipping_is_flagged():
    calibration = fit_spi3(reference_frame())
    frame = reference_frame().iloc[:3].copy()
    frame["rain_mm"] = 0.0
    result = transform_spi3(frame, calibration)
    assert np.isfinite(result.loc[2, "spi3"])
    assert result.loc[2, "cdf_clipped"]
    assert result.loc[2, "quality_flag"] == "suspect"
