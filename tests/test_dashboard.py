"""Dashboard checks: interface/CSV consistency, gaps, exports and unavailable states.

Tests marked with `local` read the prepared tables, which are not in Git; they are
skipped on a clone without data. Other fixtures are SCÉNARIO FICTIF.
"""

import hashlib
import io
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from aquamind.config import PROJECT_ROOT
from aquamind.dashboard import data, figures, views

APP = str(PROJECT_ROOT / "app/streamlit_app.py")
local = pytest.mark.skipif(not (PROJECT_ROOT / "data/processed/forecast.csv").exists(),
                           reason="Prepared local data absent")


@pytest.fixture(scope="module")
def bundle():
    return data.load_dashboard_data()


def open_page(page: str, **state) -> AppTest:
    app = AppTest.from_file(APP, default_timeout=60)
    app.session_state["page"] = page
    for key, value in state.items():
        app.session_state[key] = value
    app.run()
    assert not app.exception
    return app


def metric_values(app: AppTest) -> dict:
    return {item.label: item.value for item in app.metric}


def fictional_dams() -> pd.DataFrame:
    rows = [(d, day, value) for d, value in (("a", 10.0), ("b", 20.0)) for day in ("2026-01-01", "2026-01-03")]
    frame = pd.DataFrame(rows, columns=["dam_id", "date", "reserve_Mm3"])
    frame["date"] = pd.to_datetime(frame.date)
    return frame


def test_missing_day_stays_null_and_is_reported():
    dams = fictional_dams()
    assert data.missing_dam_dates(dams) == [pd.Timestamp("2026-01-02")]
    series = data.dam_series(dams, "a", "reserve_Mm3")
    assert len(series) == 3 and np.isnan(series["2026-01-02"])
    partial = dams.drop(index=0)  # only one of two dams absent
    assert pd.Timestamp("2026-01-01") in data.missing_dam_dates(partial)


def test_absent_or_modified_file_is_refused(tmp_path: Path):
    path = tmp_path / "forecast.csv"
    with pytest.raises(data.DataUnavailable, match="absent"):
        data.read_verified(path, "0" * 64, "forecast")
    path.write_bytes(b"x")
    assert data.read_verified(path, hashlib.sha256(b"x").hexdigest(), "forecast") == b"x"
    with pytest.raises(data.DataUnavailable, match="empreinte"):
        data.read_verified(path, "0" * 64, "forecast")


def test_unavailable_data_shows_error_without_values(monkeypatch):
    def unavailable():
        raise data.DataUnavailable("forecast : fichier absent")

    views._load.clear()
    monkeypatch.setattr(data, "load_dashboard_data", unavailable)
    try:
        app = open_page(views.PAGES[0])
    finally:
        views._load.clear()
    assert "fichier absent" in app.error[0].value
    assert not app.metric and not app.dataframe


@local
def test_overview_matches_prepared_csv():
    app = open_page(views.PAGES[0], years=(1981, 2023))
    shown = metric_values(app)
    drought = pd.read_csv(PROJECT_ROOT / "data/processed/drought_monthly.csv").set_index("month").loc["2023-12-01"]
    climate = pd.read_csv(PROJECT_ROOT / "data/processed/climate_monthly.csv").set_index("month").loc["2023-12-01"]
    dams = pd.read_csv(PROJECT_ROOT / "data/interim/dam_observation.csv")
    last = dams.loc[dams.date.eq("2026-11-30")]
    assert shown["SPI-3 (sans unité)"] == views.number(drought.spi3, signed=True)
    assert shown["Pluie du mois (mm)"] == views.number(drought.rain_mm, 1)
    assert shown["Température moyenne (°C)"] == views.number(climate.temp_c, 1)
    assert shown["Réserve totale (Mm³)"] == views.number(last.reserve_Mm3.sum(), 1)
    assert shown["Mois secs détectés"] == "2 sur 8"
    text = " ".join(item.value for item in app.sidebar.caption)
    assert "31/12/2024" in text and "30/11/2026" in text


@local
def test_drought_screen_separates_prediction_and_cutoff(bundle):
    app = open_page(views.PAGES[1])
    assert any("non estimable" in item.value for item in app.info)
    assert any("manque 6 mois secs sur 8" in item.value for item in app.warning)
    forecast = pd.read_csv(PROJECT_ROOT / "data/processed/forecast.csv")
    traces = {t.name: t for t in figures.backtest(bundle.forecast, bundle.baselines, -1.0).data}
    np.testing.assert_array_equal(traces["Prévision Ridge rétrospective"].y, forecast.spi3_pred)
    np.testing.assert_array_equal(traces["SPI-3 calculé a posteriori"].y, forecast.observed_spi3)
    assert (bundle.forecast.nominal_issue_date < bundle.forecast.target_month).all()
    # Nothing displayed or predicted beyond the last source observation.
    for trace in traces.values():
        assert pd.to_datetime(pd.Series(trace.x)).max() <= bundle.freshness["weather_last"]
    drought = pd.read_csv(PROJECT_ROOT / "data/processed/drought_monthly.csv")
    dry, wet = (figures.spi_history(bundle.drought, -1.0).data[i].y for i in (1, 0))
    np.testing.assert_array_equal(np.where(np.isnan(wet), dry, wet), drought.spi3)


@local
def test_dam_screen_selection_gap_and_absent_day(bundle):
    app = open_page(views.PAGES[2])
    assert len(app.multiselect(key="dam_selection").value) == 5
    assert len(app.dataframe[0].value) == 5
    app.date_input(key="dam_day").set_value(pd.Timestamp("2026-11-08").date()).run()
    assert any("08/11/2026" in item.value for item in app.warning) and not app.dataframe
    app.multiselect(key="dam_selection").set_value([]).run()
    assert not app.exception and any("au moins un barrage" in item.value for item in app.info)
    ids = sorted(bundle.dams.dam_id.unique())
    full = figures.dam_history(bundle.dams, ids, "fill_pct", "%")
    single = figures.dam_history(bundle.dams, ids[2:3], "fill_pct", "%")
    assert single.data[0].line.color == full.data[2].line.color
    for trace in full.data:
        values = pd.Series(np.asarray(trace.y, dtype=float), index=pd.to_datetime(pd.Series(trace.x)))
        assert values.index.max() == pd.Timestamp("2026-11-30")
        assert values.index[values.isna()].tolist() == [pd.Timestamp("2026-11-08")]


@local
def test_quality_screen_and_exports_match_sources(bundle):
    app = open_page(views.PAGES[3])
    shown = metric_values(app)
    assert [shown[f"{label} (mois)"] for label in views.QUALITY_LABELS.values()] == ["407", "119", "2"]
    assert shown["Confirmation requise (mois)"] == "35"
    marker = figures.point_map(31.6, -8.0, -1.0, "x").data
    assert len(marker) == 1 and len(marker[0].x) == 1  # one point, no surface
    exports = {
        "calculated_index_from_gridded_estimate": data.export_drought(bundle.drought, bundle.sources),
        "retrospective_prediction": data.export_forecast(bundle.forecast, bundle.sources),
        "observation": data.export_dams(bundle.dams, bundle.sources),
    }
    originals = ["data/processed/drought_monthly.csv", "data/processed/forecast.csv", "data/interim/dam_observation.csv"]
    for (kind, frame), original in zip(exports.items(), originals):
        copy = pd.read_csv(io.BytesIO(data.to_csv_bytes(frame)), encoding="utf-8-sig")
        source = pd.read_csv(PROJECT_ROOT / original)
        assert copy.kind.eq(kind).all()
        assert copy[["source_id", "source_url", "source_license", "units"]].notna().all().all()
        shared = [c for c in copy.columns if c in source.columns and c != "source_id"]
        pd.testing.assert_frame_equal(copy[shared], source[shared])
    assert exports["retrospective_prediction"].issue_date.isna().all()
