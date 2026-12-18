"""Focused monthly aggregation tests with fictitious daily values."""

import pandas as pd
import pytest

from aquamind.data.eda import aggregate_monthly


def fixture_days(start, end):
    # SCÉNARIO FICTIF: no real observations are altered or exported.
    days = pd.date_range(start, end)
    return pd.DataFrame(dict(date=days.strftime("%Y-%m-%d"), grid_id="test", rain_mm=2.0,
                             temp_c=10.0, source_id="test", quality_flag="ok", quality_notes=""))


def test_full_month_sum_mean_leap_day_and_no_source_mutation():
    daily = fixture_days("2000-02-01", "2000-02-29")
    before = daily.copy(deep=True)
    monthly = aggregate_monthly(daily)
    pd.testing.assert_frame_equal(daily, before)
    assert monthly.loc[0, "rain_mm"] == 58.0
    assert monthly.loc[0, "temp_c"] == 10.0
    assert monthly.loc[0, "expected_days"] == 29
    assert monthly.loc[0, "rain_coverage"] == 1.0


@pytest.mark.parametrize("case", ["absent_day", "null_rain", "negative_rain", "boundary_month"])
def test_incomplete_or_suspect_rain_never_becomes_partial_month_total(case):
    daily = fixture_days("2001-01-01", "2001-01-31")
    if case in ("absent_day", "boundary_month"):
        daily = daily.drop(index=15 if case == "absent_day" else 0)
    elif case == "null_rain":
        daily.loc[0, "rain_mm"] = float("nan")
        daily.loc[0, "quality_flag"] = "missing"
    else:
        daily.loc[0, "rain_mm"] = -1.0
        daily.loc[0, "quality_flag"] = "suspect"
    monthly = aggregate_monthly(daily)
    assert pd.isna(monthly.loc[0, "rain_mm"])
    assert monthly.loc[0, "rain_valid_days"] == 30
    assert monthly.loc[0, "quality_flag"] == "missing"


def test_entire_missing_month_is_explicit_and_not_zero():
    daily = fixture_days("2001-01-01", "2001-03-31")
    daily = daily.loc[pd.to_datetime(daily["date"]).dt.month != 2]
    monthly = aggregate_monthly(daily)
    assert len(monthly) == 3
    assert pd.isna(monthly.loc[1, "rain_mm"])
    assert monthly.loc[1, "observed_days"] == 0


def test_missing_temperature_does_not_discard_complete_rainfall_for_spi():
    daily = fixture_days("2001-01-01", "2001-01-31")
    daily.loc[0, "temp_c"] = float("nan")
    daily.loc[0, "quality_flag"] = "missing"
    monthly = aggregate_monthly(daily)
    assert monthly.loc[0, "rain_mm"] == 62.0
    assert monthly.loc[0, "rain_quality_flag"] == "ok"
    assert pd.isna(monthly.loc[0, "temp_c"])
    assert monthly.loc[0, "temp_quality_flag"] == "missing"
