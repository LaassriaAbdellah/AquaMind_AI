"""Read prepared tables for display; never fit, impute, forecast or write files."""

from dataclasses import dataclass
import hashlib
import io
import json
from pathlib import Path

import pandas as pd

from aquamind.config import PROJECT_ROOT, load_config, project_path
from aquamind.features.drought import read_drought_monthly


class DataUnavailable(RuntimeError):
    """A prepared file is absent or differs from its recorded fingerprint."""


@dataclass(frozen=True)
class DashboardData:
    config: dict
    drought: pd.DataFrame
    climate: pd.DataFrame
    dams: pd.DataFrame
    forecast: pd.DataFrame
    baselines: pd.DataFrame
    metrics: pd.DataFrame
    sources: pd.DataFrame
    freshness: dict


# Table -> command that rebuilds or verifies it, shown when it is unavailable.
RECOVERY = {
    "climate_monthly": "python -X utf8 -m aquamind.data.eda",
    "drought_monthly": "python -X utf8 -m aquamind.features.drought",
    "dam_observation": "python -X utf8 -m aquamind.data.dams",
    "source_registry": "python -X utf8 -m aquamind.data.prepare_raw",
    "forecast": "python -X utf8 scripts/verify_model_release.py",
    "test_predictions": "python -X utf8 -m aquamind.models.evaluation",
}


def read_verified(path: Path, expected_sha256: str, name: str) -> bytes:
    """Return the bytes only if they match the fingerprint recorded upstream."""
    if not path.is_file():
        raise DataUnavailable(f"{name} : fichier absent ({path.name}). Commande : {RECOVERY[name]}")
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != expected_sha256:
        raise DataUnavailable(f"{name} : empreinte différente de la version validée ({path.name}). "
                              "Aucune valeur n'est affichée ; vérifier l'origine de la modification.")
    return content


def _json(path: Path) -> dict:
    if not path.is_file():
        raise DataUnavailable(f"Preuve absente : {path.name}. Voir README.md pour régénérer les artefacts.")
    return json.loads(path.read_text(encoding="utf-8"))


def load_dashboard_data(root: Path = PROJECT_ROOT) -> DashboardData:
    """Load every table against the hashes recorded by M01, M02 and M03."""
    config = load_config(root)
    reports = project_path(config, "reports", root)
    frozen = _json(root / "docs/m02_freeze_manifest.json")["release"]["files"]
    release = _json(root / "docs/m03_04_release.json")["export"]
    result = _json(root / "docs/m03_03_test_result.json")
    dam_report = _json(reports / "dam_normalization.json")
    expected = {
        "climate_monthly": frozen["data/processed/climate_monthly.csv"]["sha256"],
        "drought_monthly": frozen["data/processed/drought_monthly.csv"]["sha256"],
        "source_registry": frozen["data/interim/source_registry.csv"]["sha256"],
        "dam_observation": dam_report["output_sha256"],
        "forecast": release["forecast_sha256"],
    }
    paths = {name: project_path(config, name, root, "outputs") for name in expected}
    raw = {name: read_verified(paths[name], digest, name) for name, digest in expected.items()}
    predictions = read_verified(reports / "final_evaluation/test_predictions.csv",
                                result["receipt"]["predictions_sha256"], "test_predictions")

    drought = read_drought_monthly(paths["drought_monthly"])
    climate = pd.read_csv(io.BytesIO(raw["climate_monthly"]))
    dams = pd.read_csv(io.BytesIO(raw["dam_observation"]))
    forecast = pd.read_csv(io.BytesIO(raw["forecast"]))
    baselines = pd.read_csv(io.BytesIO(predictions))
    for frame, columns in ((drought, ["month"]), (climate, ["month"]), (dams, ["date"]),
                           (forecast, ["target_month", "feature_month", "nominal_issue_date"]),
                           (baselines, ["target_month"])):
        for column in columns:
            frame[column] = pd.to_datetime(frame[column], format="%Y-%m-%d")
    freshness = dict(weather_last=pd.Timestamp(release["last_available_source_date"]),
                     forecast_last=forecast.target_month.max(),
                     dams_first=dams.date.min(), dams_last=dams.date.max())
    return DashboardData(config, drought, climate, dams, forecast, baselines,
                         pd.DataFrame(result["metrics"]), pd.read_csv(io.BytesIO(raw["source_registry"])), freshness)


def filter_years(frame: pd.DataFrame, column: str, first: int, last: int) -> pd.DataFrame:
    return frame.loc[frame[column].dt.year.between(first, last)].copy()


def missing_dam_dates(dams: pd.DataFrame) -> list[pd.Timestamp]:
    """Calendar days inside the observed range on which at least one dam is absent."""
    counts = dams.groupby("date").dam_id.nunique()
    calendar = pd.date_range(dams.date.min(), dams.date.max(), freq="D")
    counts = counts.reindex(calendar, fill_value=0)
    return counts.index[counts < dams.dam_id.nunique()].tolist()


def dam_series(dams: pd.DataFrame, dam_id: str, column: str) -> pd.Series:
    """One dam on the full daily calendar; absent days stay null, never filled."""
    calendar = pd.date_range(dams.date.min(), dams.date.max(), freq="D")
    return dams.loc[dams.dam_id.eq(dam_id)].set_index("date")[column].reindex(calendar)


def dam_snapshot(dams: pd.DataFrame, day: pd.Timestamp) -> pd.DataFrame:
    """Published values on one observed day; empty when the source has no record."""
    columns = ["dam_name_source", "capacity_Mm3", "reserve_Mm3", "fill_pct", "quality_flag", "source_file"]
    return dams.loc[dams.date.eq(pd.Timestamp(day)), columns].reset_index(drop=True)


def _source_columns(frame: pd.DataFrame, sources: pd.DataFrame, source_id: str) -> pd.DataFrame:
    rows = sources.loc[sources.source_id.eq(source_id)]
    if rows.empty:
        raise DataUnavailable(f"Provenance absente du registre : {source_id}")
    frame["source_id"] = source_id
    frame["source_url"] = rows.url.iloc[0]
    frame["source_license"] = rows.license.iloc[0]
    return frame


def _iso(frame: pd.DataFrame) -> pd.DataFrame:
    for column in frame.select_dtypes(include="datetime").columns:
        frame[column] = frame[column].dt.strftime("%Y-%m-%d")
    return frame


def export_drought(drought: pd.DataFrame, sources: pd.DataFrame) -> pd.DataFrame:
    """Calculated index with units in names; missing SPI remains blank."""
    columns = ["grid_id", "month", "rain_mm", "rain_3m_mm", "spi3", "spi_class", "quality_flag",
               "independent_confirmation_required", "calibration_id", "dataset_version"]
    frame = drought[columns].copy()
    frame.insert(0, "kind", "calculated_index_from_gridded_estimate")
    frame["units"] = "rain_mm: mm/month; rain_3m_mm: mm/3 months; spi3: dimensionless"
    return _iso(_source_columns(frame, sources, "nasa_power_daily"))


def export_forecast(forecast: pd.DataFrame, sources: pd.DataFrame) -> pd.DataFrame:
    """Archived retrospective predictions, with unknown real issue date left blank."""
    columns = ["kind", "grid_id", "nominal_issue_date", "issue_date", "target_month", "horizon_months",
               "spi3_pred", "observed_spi3", "target_quality_flag", "model_version", "dataset_version",
               "calibration_id", "availability_status", "operational_validation"]
    frame = forecast[columns].copy()
    frame["uncertainty"] = "not_estimable"
    frame["units"] = "spi3_pred, observed_spi3: dimensionless"
    return _iso(_source_columns(frame, sources, "nasa_power_daily"))


def export_dams(dams: pd.DataFrame, sources: pd.DataFrame) -> pd.DataFrame:
    columns = ["dam_id", "dam_name_source", "date", "capacity_Mm3", "reserve_Mm3", "fill_pct",
               "quality_flag", "source_file"]
    frame = dams[columns].copy()
    frame.insert(0, "kind", "observation")
    frame["units"] = "capacity_Mm3, reserve_Mm3: million m3; fill_pct: percent"
    return _iso(_source_columns(frame, sources, "abh_tensift"))


def to_csv_bytes(frame: pd.DataFrame) -> bytes:
    """UTF-8 with BOM so accented source labels open correctly in Excel."""
    return frame.to_csv(index=False, lineterminator="\n").encode("utf-8-sig")
