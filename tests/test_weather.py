"""Essential daily normalization cases; all test records are fictitious."""

import pandas as pd
import pytest

from aquamind.data.weather import combine_nasa, normalize_nasa


def example(dates, rain, temp):
    # SCÉNARIO FICTIF: isolated fixtures, not real observations.
    return pd.DataFrame({"date": dates, "PRECTOTCORR": rain, "T2M": temp})


def extras(frame):
    return frame.assign(T2M_MIN="0", T2M_MAX="20", RH2M="50", WS2M="2", ALLSKY_SFC_SW_DWN="10")


def test_date_numeric_conversion_missing_codes_and_identical_duplicates():
    source = example(["20000228", "20000229", "20000301", "20000301"],
                     ["1.5", "-999", "bad", "bad"], ["10", "", "inf", "inf"])
    before = source.copy(deep=True)
    frame, report = normalize_nasa(source)
    pd.testing.assert_frame_equal(source, before)
    assert frame["date"].tolist() == ["2000-02-28", "2000-02-29", "2000-03-01"]
    assert frame.loc[0, "rain_mm"] == 1.5
    assert frame.loc[1:, ["rain_mm", "temp_c"]].isna().all().all()
    assert report["identical_duplicates_removed"] == 1
    assert report["value_issues"]["rain_mm"]["sentinel"] == 1
    assert report["value_issues"]["rain_mm"]["invalid_numeric"] == 1


@pytest.mark.parametrize("case", ["bad_date", "conflicting_duplicates"])
def test_rejects_unusable_dates_and_ambiguous_source_rows(case):
    source = example(["20000230"] if case == "bad_date" else ["20000101", "20000101"],
                     ["1"] if case == "bad_date" else ["1", "2"],
                     ["10"] if case == "bad_date" else ["10", "10"])
    with pytest.raises(ValueError):
        normalize_nasa(source)


def test_join_compares_overlap_preserves_long_values_and_flags_conflicts():
    long, _ = normalize_nasa(example(["19991231", "20000101"], ["2", "3"], ["10", "11"]))
    short, _ = normalize_nasa(extras(example(["20000101"], ["4"], ["11"])))
    result, report = combine_nasa(long, short, "test")
    assert len(result) == 2 and result["date"].is_unique
    assert result.loc[1, "rain_mm"] == 3  # disagreement never averaged away
    assert result.loc[1, "quality_flag"] == "suspect"
    assert report["comparison"]["rain_mm"]["differing_values"] == 1
    assert result.loc[0, "optional_data_status"] == "not_provided"
    assert pd.isna(result.loc[0, "rh_pct"])


def test_missing_calendar_days_stay_null_and_missing_long_is_not_filled():
    long, report = normalize_nasa(example(["20000101", "20000103"], ["-999", "2"], ["10", "11"]))
    short, _ = normalize_nasa(extras(example(["20000101", "20000103"], ["1", "2"], ["10", "11"])))
    result, comparison = combine_nasa(long, short, "test")
    assert report["missing_dates"] == ["2000-01-02"]
    assert comparison["added_missing_days"] == 1
    assert pd.isna(result.loc[0, "rain_mm"])  # short value is not used as imputation
    assert result.loc[1, ["rain_mm", "temp_c", "rh_pct"]].isna().all()
    assert result.loc[1, "quality_flag"] == "missing"
    assert result.loc[1, "optional_data_status"] == "missing"


def test_suspect_values_are_preserved_and_flagged():
    source = extras(example(["20000101"], ["-2"], ["10"]))
    source["RH2M"] = "120"
    short, report = normalize_nasa(source)
    long, _ = normalize_nasa(example(["20000101"], ["-2"], ["10"]))
    result, _ = combine_nasa(long, short, "test")
    assert result.loc[0, "rain_mm"] == -2
    assert result.loc[0, "rh_pct"] == 120
    assert result.loc[0, "quality_flag"] == "suspect"
    assert report["suspect_rows"] == 1
