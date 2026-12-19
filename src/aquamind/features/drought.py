"""Final monthly SPI table: frozen transformation, labels and explicit review flags."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from aquamind.config import PROJECT_ROOT, load_config, project_path
from aquamind.features.spi import transform_spi3


SCHEMA_VERSION = "drought-monthly-v1"
CLASS_INTERVALS = {
    "extremely_dry": "SPI <= -2",
    "severely_dry": "-2 < SPI <= -1.5",
    "moderately_dry": "-1.5 < SPI <= -1",
    "near_normal": "-1 < SPI < 1",
    "moderately_wet": "1 <= SPI < 1.5",
    "very_wet": "1.5 <= SPI < 2",
    "extremely_wet": "SPI >= 2",
}


def classify_spi(spi: pd.Series) -> pd.Series:
    """Classify unrounded scores; missing stays null and infinity is rejected."""
    values = spi.to_numpy(dtype=float, na_value=np.nan)
    if np.isinf(values).any():
        raise ValueError("Infinite SPI cannot be classified")
    classes = np.select(
        [values <= -2, values <= -1.5, values <= -1, values < 1,
         values < 1.5, values < 2, values >= 2],
        list(CLASS_INTERVALS), default="")
    return pd.Series(classes, index=spi.index, dtype="string").replace("", pd.NA)


def build_drought_monthly(monthly: pd.DataFrame, calibration: dict,
                          diagnostics: pd.DataFrame,
                          reviewed_rain_dates: tuple[str, ...] = ()) -> pd.DataFrame:
    """Apply frozen SPI and attach retrospective review metadata, never refit."""
    if (calibration["reference_start"], calibration["reference_end"]) != ("1981-01-01", "2010-12-01"):
        raise ValueError("The MVP requires frozen calibration 1981-2010")
    if diagnostics["calendar_month"].duplicated().any() or set(diagnostics["calendar_month"]) != set(range(1, 13)):
        raise ValueError("Expected exactly twelve reference diagnostics")
    result = transform_spi3(monthly, calibration)
    # Carry source monthly rainfall separately from the validated rolling input.
    details = monthly[["grid_id", "month", "rain_mm", "rain_coverage", "rain_quality_flag",
                       "source_id", "time_standard"]].rename(columns={"rain_mm": "source_rain_mm"})
    result = result.merge(details, on=["grid_id", "month"], how="left", validate="one_to_one")
    result["rain_mm"] = result.pop("source_rain_mm")
    result["rain_quality_flag"] = result["rain_quality_flag"].fillna("missing")
    result["rain_coverage"] = result["rain_coverage"].fillna(0.0)
    # Product identity is known even for an explicit absent calendar month.
    for column in ("source_id", "time_standard"):
        if monthly[column].nunique(dropna=False) != 1 or monthly[column].isna().any():
            raise ValueError(f"Expected a single known {column}")
        result[column] = result[column].fillna(monthly[column].iloc[0])
    dates = pd.to_datetime(result["month"])
    valid_rain = result["rain_mm"].notna() & result["rain_coverage"].eq(1) & result["rain_quality_flag"].eq("ok")
    result["rain_3m_valid_months"] = valid_rain.astype(int).rolling(3, min_periods=1).sum().astype(int)
    result["window_start"] = (dates - pd.DateOffset(months=2)).dt.strftime("%Y-%m-%d")
    result["spi_class"] = classify_spi(result["spi3"])
    result["is_drought"] = result["spi3"].le(-1).astype("boolean").mask(result["spi3"].isna())
    diagnostic = diagnostics.set_index("calendar_month")
    month = dates.dt.month
    result["calibration_n_valid"] = month.map(lambda m: calibration["parameters"][str(m)]["n_valid"])
    result["calibration_warning"] = month.map(diagnostic["ad_bootstrap_p"]).lt(.05)
    result["outside_reference_range"] = (result["rain_3m_mm"].lt(month.map(diagnostic["reference_min_mm"])) |
                                          result["rain_3m_mm"].gt(month.map(diagnostic["reference_max_mm"])))
    result["extreme_spi"] = result["spi3"].abs().ge(2)
    result["reviewed_event_in_window"] = False
    for event in reviewed_rain_dates:
        event_month = pd.Timestamp(event).to_period("M").to_timestamp()
        result["reviewed_event_in_window"] |= dates.between(event_month, event_month + pd.DateOffset(months=2))
    result["independent_confirmation_required"] = (
        result["extreme_spi"] | result["outside_reference_range"] | result["reviewed_event_in_window"])
    reasons = {
        "calibration_warning": "gamma_fit_raw_ad_alert_not_rejected_after_holm",
        "outside_reference_range": "accumulation_outside_reference_range",
        "extreme_spi": "extreme_spi_tail_uncertainty",
        "reviewed_event_in_window": "reviewed_rain_event_requires_independent_confirmation",
    }
    for flag, note in reasons.items():
        result.loc[result[flag], "quality_notes"] = result.loc[result[flag], "quality_notes"].map(
            lambda existing: ";".join(filter(None, [existing, note])))
    needs_review = result["independent_confirmation_required"] | result["calibration_warning"]
    result.loc[needs_review & result["spi3"].notna(), "quality_flag"] = "suspect"
    result.loc[result["spi3"].isna(), "quality_flag"] = "missing"
    result["calibration_reference_start"] = calibration["reference_start"]
    result["calibration_reference_end"] = calibration["reference_end"]
    return result


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_drought_monthly(path: Path) -> pd.DataFrame:
    """Preserve nullable labels/booleans and empty notes during CSV round trip."""
    booleans = ["is_drought", "cdf_clipped", "calibration_warning", "outside_reference_range",
                "extreme_spi", "reviewed_event_in_window", "independent_confirmation_required"]
    return pd.read_csv(path, keep_default_na=False,
                       na_values={c: [""] for c in ("rain_mm", "rain_3m_mm", "spi3", "spi_class", "is_drought")},
                       dtype={**{c: "boolean" for c in booleans}, "spi_class": "string"})


def run_drought_monthly(root: Path = PROJECT_ROOT) -> dict:
    """Export a hash-versioned CSV and sidecar without rewriting prior evidence."""
    config = load_config(root)
    reports = project_path(config, "reports", root) / "spi3"
    monthly_path = project_path(config, "climate_monthly", root, "outputs")
    calibration_path = reports / "calibration.json"
    validation_path = reports / "validation/summary.json"
    diagnostics_path = reports / "validation/gamma_diagnostics.csv"
    registry_path = project_path(config, "source_registry", root, "outputs")
    paths = {"climate_monthly": monthly_path, "calibration": calibration_path,
             "validation": validation_path, "diagnostics": diagnostics_path, "source_registry": registry_path}
    hashes = {name: sha256(path) for name, path in paths.items()}
    calibration = json.loads(calibration_path.read_text(encoding="utf-8"))
    validation = json.loads(validation_path.read_text(encoding="utf-8"))
    implementation = json.loads((reports / "implementation_summary.json").read_text(encoding="utf-8"))
    if hashes["climate_monthly"] != implementation["input_sha256"]:
        raise ValueError("Monthly input differs from M02-01")
    if (hashes["calibration"] != validation["calibration_sha256"] or
            calibration["calibration_id"] != validation["calibration_id"] or
            not validation["calibration_unchanged"] or not validation["scores_unchanged"]):
        raise ValueError("Calibration is not the M02-02 reviewed calibration")
    diagnostics = pd.read_csv(diagnostics_path)
    if set(diagnostics.loc[diagnostics.ad_bootstrap_p < .05, "calendar_month"]) != set(validation["raw_reject_months"]):
        raise ValueError("Diagnostics differ from reviewed raw alerts")
    if diagnostics.ad_holm_p.lt(.05).any():
        raise ValueError("New rejected Gamma fits require explicit scientific review")
    events = sorted({audit["max_daily_rain_date"] for extreme in validation["extremes"] if extreme["spi3"] >= 2
                     for audit in extreme["raw_source_audit"].values() if audit["status"] == "checked"})
    output = build_drought_monthly(pd.read_csv(monthly_path), calibration, diagnostics, tuple(events))
    prior = pd.read_csv(reports / "implementation_values.csv")
    pd.testing.assert_frame_equal(output[["grid_id", "month", "rain_mm", "rain_3m_mm", "spi3", "calibration_id"]],
                                  prior[["grid_id", "month", "rain_mm", "rain_3m_mm", "spi3", "calibration_id"]])
    registry = pd.read_csv(registry_path)
    nasa_sources = registry.loc[registry["source_id"].eq("nasa_power_daily")].to_dict("records")
    if not nasa_sources:
        raise ValueError("NASA provenance missing from source registry")
    version = SCHEMA_VERSION + "-" + hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()[:16]
    output["dataset_version"] = version
    destination = project_path(config, "drought_monthly", root, "outputs")
    metadata_path = destination.with_suffix(".metadata.json")
    destination.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(destination, index=False, lineterminator="\n")
    pd.testing.assert_frame_equal(output, read_drought_monthly(destination), check_dtype=False)
    if hashes != {name: sha256(path) for name, path in paths.items()}:
        raise ValueError("An input artifact changed during export")
    metadata = dict(schema_version=SCHEMA_VERSION, dataset_version=version,
                    generated_at_utc=datetime.now(timezone.utc).isoformat(),
                    file=destination.relative_to(root).as_posix(), csv_sha256=sha256(destination),
                    calibration_id=calibration["calibration_id"], reference_start=calibration["reference_start"],
                    reference_end=calibration["reference_end"], inputs={name: dict(path=path.relative_to(root).as_posix(), sha256=hashes[name]) for name, path in paths.items()},
                    classes=CLASS_INTERVALS, classification_source="WMO-No.1090 (2012), Table 1; continuous bounds, no rounding",
                    classification_url="https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf",
                    drought_rule="SPI <= -1; monthly indicator, not full drought-event segmentation",
                    confirmation_rule="abs(SPI)>=2 OR cumulative rain outside same-calendar reference range OR reviewed rain event in window; review only, no exclusion",
                    reviewed_rain_dates=events, source_records=nasa_sources,
                    precipitation_source_rule="M01-02: core rain from nasa_marrakech_1981_2024.csv; shorter export used for overlap audit, not independent confirmation",
                    quality_policy={"missing": "SPI undefined; label and drought indicator remain null",
                                    "suspect": "Finite SPI with numerical, calibration or observation-review warning; value retained",
                                    "ok": "Implemented checks passed; no independent validation implied"},
                    metadata_only_columns=["quality_flag", "quality_notes", "calibration_warning", "outside_reference_range",
                                           "extreme_spi", "reviewed_event_in_window", "independent_confirmation_required"],
                    units={"rain_mm": "mm/month", "rain_3m_mm": "mm/3 months", "spi3": "dimensionless", "rain_coverage": "fraction"},
                    scope="Single NASA grid near Marrakech; LST; calculated meteorological index, not a forecast",
                    limitations=["Reference 29/30 samples; no independently verified extreme probabilities",
                                 "Raw AD alerts for February/March; no rejection after Holm",
                                 "Quality/review flags are retrospective metadata, not ML inputs or automatic exclusion rules",
                                 "No independent confirmation available; false review flag does not imply independent validation",
                                 "Raw sources, frozen calibration and all SPI scores preserved; no refit or clipping added"],
                    rows=len(output), finite_spi=int(output.spi3.notna().sum()),
                    missing_months=output.loc[output.spi3.isna(), "month"].tolist(),
                    class_counts=output.spi_class.fillna("missing").value_counts().to_dict(),
                    quality_counts=output.quality_flag.value_counts().to_dict(),
                    drought_months=int(output.is_drought.sum()),
                    confirmation_count=int(output.independent_confirmation_required.sum()),
                    calibration_warning_count=int(output.calibration_warning.sum()),
                    outside_reference_count=int(output.outside_reference_range.sum()),
                    reviewed_event_months=output.loc[output.reviewed_event_in_window, "month"].tolist(),
                    extremes=[output.loc[output.spi3.idxmin(), ["month", "spi3", "spi_class", "quality_flag"]].to_dict(),
                              output.loc[output.spi3.idxmax(), ["month", "spi3", "spi_class", "quality_flag"]].to_dict()])
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return metadata


if __name__ == "__main__":
    print(json.dumps(run_drought_monthly(), ensure_ascii=False, indent=2))
