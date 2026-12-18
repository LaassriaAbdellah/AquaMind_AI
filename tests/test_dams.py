"""Essential checks on fictitious dam records, without network or real-data edits."""

import pandas as pd
import pytest

from aquamind.data.dams import normalize_dams


NAMES = {"Test dam": "test_dam"}
PERIODS = {"test.xlsx": ("2026-11-01", "2026-11-30")}


def example():
    # SCÉNARIO FICTIF: test fixture, never exported as real observations.
    return pd.DataFrame({"date": ["2026-11-07", "2026-11-09"],
                         "barrage": ["Test dam"] * 2, "capacite_normale_Mm3": ["10", "10"],
                         "reserve_Mm3": ["5", "6"], "taux_remplissage_pct": ["50", "60"],
                         "source_file": ["test.xlsx"] * 2})


def test_units_provenance_duplicates_and_missing_day_without_imputation():
    frame = example()
    source = pd.concat([frame, frame.iloc[[0]]], ignore_index=True)
    before = source.copy(deep=True)
    output, report = normalize_dams(source, NAMES, PERIODS)
    pd.testing.assert_frame_equal(source, before)
    assert len(output) == 2
    assert output["capacity_Mm3"].tolist() == [10.0, 10.0]
    assert output["fill_pct_recalculated"].tolist() == [50.0, 60.0]
    assert output["dam_name_source"].tolist() == ["Test dam"] * 2
    assert output["source_file"].tolist() == ["test.xlsx"] * 2
    assert report["identical_duplicates_removed"] == 1
    assert report["coverage"]["test_dam"]["missing_dates"] == ["2026-11-08"]


@pytest.mark.parametrize("case", ["invalid_date", "duplicate_conflict", "unknown_dam", "unknown_source", "source_date_mismatch"])
def test_rejects_ambiguous_keys_dates_and_provenance(case):
    frame = example()
    if case == "invalid_date":
        frame.loc[0, "date"] = "2026-11-31"
    elif case == "duplicate_conflict":
        frame.loc[1, "date"] = frame.loc[0, "date"]
    elif case == "unknown_dam":
        frame.loc[0, "barrage"] = "unknown"
    elif case == "unknown_source":
        frame.loc[0, "source_file"] = "unknown.xlsx"
    else:
        frame.loc[0, "date"] = "2026-10-31"
    with pytest.raises(ValueError):
        normalize_dams(frame, NAMES, PERIODS)


def test_missing_and_invalid_measurements_remain_null_without_recalculation_fill():
    frame = example()
    frame.loc[0, "reserve_Mm3"] = "-999"
    frame.loc[1, "capacite_normale_Mm3"] = "bad"
    frame.loc[1, "taux_remplissage_pct"] = ""
    output, report = normalize_dams(frame, NAMES, PERIODS)
    assert output["quality_flag"].tolist() == ["missing", "missing"]
    assert pd.isna(output.loc[0, "reserve_Mm3"])
    assert output["fill_pct_recalculated"].isna().all()
    assert pd.isna(output.loc[1, "fill_pct"])
    assert report["numeric_issues"]["reserve_Mm3"]["sentinel"] == 1


@pytest.mark.parametrize("fill,flag", [(50.01, "ok"), (50.011, "suspect")])
def test_fill_tolerance_in_percentage_points(fill, flag):
    frame = example()
    frame.loc[0, "taux_remplissage_pct"] = str(fill)
    output, _ = normalize_dams(frame, NAMES, PERIODS)
    assert output.loc[0, "quality_flag"] == flag
    assert output.loc[0, "fill_pct"] == fill  # published number is preserved


def test_nonphysical_values_are_preserved_flagged_and_zero_capacity_not_divided():
    frame = example()
    frame.loc[0, "capacite_normale_Mm3"] = "0"
    frame.loc[1, "reserve_Mm3"] = "12"
    frame.loc[1, "taux_remplissage_pct"] = "120"
    output, report = normalize_dams(frame, NAMES, PERIODS)
    assert output["quality_flag"].tolist() == ["suspect", "suspect"]
    assert pd.isna(output.loc[0, "fill_pct_recalculated"])
    assert output.loc[1, "reserve_Mm3"] == 12.0
    assert report["issue_counts"]["reserve_above_capacity"] == 2
