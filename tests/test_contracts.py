"""Essential config and first table-contract checks, entirely offline."""

from copy import deepcopy
from datetime import date
import pandas as pd
import pytest

from aquamind.config import PROJECT_ROOT, load_config, project_path, validate_config
from aquamind.data.contracts import validate_climate_daily


def test_configuration_and_paths_do_not_depend_on_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    config = load_config()
    assert project_path(config, "raw") == PROJECT_ROOT / "data/raw"
    assert config["spi"]["reference_start"] == date(1981, 1, 1)
    assert config["spi"]["reference_end"] == date(2010, 12, 1)
    expected = [(2011, 2018), (2019, 2021), (2022, 2024)]
    for name, (start, end) in zip(("train", "validation", "test"), expected):
        assert config["splits"][name] == {"start": date(start, 1, 1), "end": date(end, 12, 1)}


def test_configuration_rejects_overlap_and_unsafe_output_paths():
    config = load_config()
    bad = deepcopy(config)
    bad["splits"]["validation"]["start"] = date(2018, 12, 1)
    with pytest.raises(ValueError, match="nonoverlapping"):
        validate_config(bad)
    for path in ("../outside.csv", "inputs/overwritten.csv"):
        bad = deepcopy(config)
        bad["outputs"]["climate_daily"] = path
        with pytest.raises(ValueError):
            validate_config(bad)


@pytest.fixture
def climate_frame():
    # SCÉNARIO FICTIF: small contract fixture, never exported as observations.
    return pd.DataFrame({
        "grid_id": ["test_grid", "test_grid"],
        "date": ["2000-01-01", "2000-01-02"],
        "rain_mm": [1.0, float("nan")], "temp_c": [10.0, 11.0],
        "source_id": ["test_source", "test_source"],
        "quality_flag": ["ok", "missing"],
    })


def test_climate_contract_preserves_missing_values_and_input(climate_frame):
    before = climate_frame.copy(deep=True)
    validate_climate_daily(climate_frame)
    pd.testing.assert_frame_equal(climate_frame, before)


@pytest.mark.parametrize("case", ["missing_column", "duplicate_key", "bad_date", "numeric_string", "unflagged_missing", "sentinel", "unflagged_negative_rain"])
def test_climate_contract_rejects_invalid_inputs(climate_frame, case):
    if case == "missing_column":
        climate_frame = climate_frame.drop(columns="source_id")
    elif case == "duplicate_key":
        climate_frame.loc[1, "date"] = climate_frame.loc[0, "date"]
    elif case == "bad_date":
        climate_frame.loc[0, "date"] = "20000230"
    elif case == "numeric_string":
        climate_frame["rain_mm"] = ["1.0", ""]
    elif case == "unflagged_missing":
        climate_frame.loc[1, "quality_flag"] = "ok"
    elif case == "sentinel":
        climate_frame.loc[0, "temp_c"] = -999.0
    elif case == "unflagged_negative_rain":
        climate_frame.loc[0, "rain_mm"] = -1.0
    with pytest.raises(ValueError):
        validate_climate_daily(climate_frame)
