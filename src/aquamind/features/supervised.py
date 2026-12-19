"""Causal monthly features and target-month splits for retrospective SPI-3(t+1)."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from aquamind.config import PROJECT_ROOT, load_config, project_path
from aquamind.features.drought import read_drought_monthly


SCHEMA_VERSION = "supervised-spi3-v1"
FEATURES = ["spi3_t", "spi3_t_minus1", "spi3_t_minus2", "rain_mm_t", "rain_mm_t_minus1",
            "rain_mm_t_minus2", "rain_3m_mm_t", "rain_anomaly_mm_t", "target_month_sin", "target_month_cos"]
TARGET = "target_spi3"


def calendar_input(drought: pd.DataFrame) -> pd.DataFrame:
    """Reindex before shifting so a missing month is never skipped."""
    columns = ["grid_id", "month", "rain_mm", "rain_3m_mm", "spi3"]
    if drought.empty or not set(columns).issubset(drought) or not drought.columns.is_unique:
        raise ValueError("Expected nonempty monthly SPI/rain input with unique columns")
    if drought.grid_id.isna().any() or drought.grid_id.nunique() != 1:
        raise ValueError("Exactly one known grid is required")
    dates = pd.to_datetime(drought.month, format="%Y-%m-%d", errors="coerce")
    if dates.isna().any() or dates.duplicated().any() or not dates.dt.is_month_start.all() or not drought.month.str.fullmatch(r"\d{4}-\d{2}-01").all():
        raise ValueError("Expected unique ISO month starts")
    frame = drought[columns].copy()
    for column in ("rain_mm", "rain_3m_mm", "spi3"):
        if not pd.api.types.is_numeric_dtype(frame[column]) or pd.api.types.is_bool_dtype(frame[column]):
            raise ValueError(f"Expected numeric {column}")
        if not np.isfinite(frame[column].dropna().to_numpy(dtype=float)).all():
            raise ValueError(f"Nonfinite {column}")
    if frame[["rain_mm", "rain_3m_mm"]].lt(0).any().any():
        raise ValueError("Negative rainfall")
    if "rain_coverage" in drought:
        frame.loc[~drought.rain_coverage.eq(1), "rain_mm"] = np.nan
    if "rain_quality_flag" in drought:
        frame.loc[~drought.rain_quality_flag.eq("ok"), "rain_mm"] = np.nan
    frame.index = pd.DatetimeIndex(dates)
    frame = frame.drop(columns="month").sort_index()
    frame = frame.reindex(pd.date_range(frame.index.min(), frame.index.max(), freq="MS"))
    frame["grid_id"] = drought.grid_id.iloc[0]
    return frame


def fit_rain_reference(frame: pd.DataFrame, start: str, end: str) -> pd.DataFrame:
    """Fit only a fixed pre-forecast seasonal rainfall mean, never a ML scaler."""
    reference = frame.loc[start:end, "rain_mm"]
    result = reference.groupby(reference.index.month).agg(["mean", "count"])
    if set(result.index) != set(range(1, 13)) or result["count"].lt(1).any():
        raise ValueError("All twelve reference rainfall means are required")
    result.index.name = "calendar_month"
    return result.rename(columns={"mean": "mean_rain_mm", "count": "n_valid"})


def build_supervised(drought: pd.DataFrame, rain_reference: pd.DataFrame, splits: dict) -> pd.DataFrame:
    """Build features at t and outcomes at t+1; publication dates remain unknown."""
    source = calendar_input(drought)
    dates = source.index
    target_dates = dates + pd.DateOffset(months=1)
    result = pd.DataFrame({"grid_id": source.grid_id.to_numpy(), "feature_month": dates.strftime("%Y-%m-%d"),
                           "feature_window_start": (dates - pd.DateOffset(months=4)).strftime("%Y-%m-%d"),
                           "feature_max_date": (dates + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d"),
                           "nominal_issue_date": (dates + pd.offsets.MonthEnd(0)).strftime("%Y-%m-%d"),
                           "actual_issue_date": "", "availability_status": "unknown_retrospective_assumption",
                           "target_month": target_dates.strftime("%Y-%m-%d")})
    for lag in range(3):
        suffix = "t" if lag == 0 else f"t_minus{lag}"
        result[f"spi3_{suffix}"] = source.spi3.shift(lag).to_numpy()
        result[f"rain_mm_{suffix}"] = source.rain_mm.shift(lag).to_numpy()
    result["rain_3m_mm_t"] = source.rain_3m_mm.to_numpy()
    seasonal_mean = pd.Series(dates.month).map(rain_reference.mean_rain_mm)
    result["rain_anomaly_mm_t"] = result.rain_mm_t - seasonal_mean
    angle = 2 * np.pi * (target_dates.month - 1) / 12
    result["target_month_sin"] = np.sin(angle)
    result["target_month_cos"] = np.cos(angle)
    result[TARGET] = source.spi3.shift(-1).to_numpy()
    result["target_is_drought"] = result[TARGET].le(-1).astype("boolean").mask(result[TARGET].isna())
    result["split"] = "outside_period"
    last_end = None
    for name in ("train", "validation", "test"):
        start, end = (str(splits[name][key]) for key in ("start", "end"))
        if start > end or (last_end is not None and start <= last_end):
            raise ValueError("Target splits must be ordered and disjoint")
        result.loc[result.target_month.between(start, end), "split"] = name
        last_end = end
    result["eligible"] = result[FEATURES + [TARGET]].notna().all(axis=1) & result.split.ne("outside_period")
    result["exclusion_reason"] = ""
    for mask, reason in [(result.split.eq("outside_period"), "outside_target_splits"),
                         (result[TARGET].isna(), "missing_target"),
                         (result[FEATURES].isna().any(axis=1), "missing_features")]:
        result.loc[mask, "exclusion_reason"] = result.loc[mask, "exclusion_reason"].map(lambda text: ";".join(filter(None, [text, reason])))
    return result


def validate_temporal_rows(frame: pd.DataFrame) -> None:
    """Check a theoretical backtest clock, without certifying real availability."""
    if frame.duplicated(["grid_id", "target_month"]).any():
        raise ValueError("Duplicate target key")
    feature = pd.to_datetime(frame.feature_month)
    maximum = pd.to_datetime(frame.feature_max_date)
    issue = pd.to_datetime(frame.nominal_issue_date)
    target = pd.to_datetime(frame.target_month)
    if not (maximum.le(issue) & issue.lt(target)).all():
        raise ValueError("Feature/nominal issue/target chronology violated")
    if not target.eq(feature + pd.DateOffset(months=1)).all():
        raise ValueError("Target must be next calendar month")
    if not frame.actual_issue_date.eq("").all():
        raise ValueError("No actual issue dates are established in this retrospective dataset")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export_unchanged(path: Path, frame: pd.DataFrame) -> str:
    """Preserve any already sealed output; identical bytes may be reused."""
    data = frame.to_csv(index=False, lineterminator="\n").encode("utf-8")
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f"Existing sealed output differs: {path.name}; review/version explicitly")
    if not path.exists():
        path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def prepare_supervised(root: Path = PROJECT_ROOT, *, retrospective: bool = False) -> dict:
    if not retrospective:
        raise ValueError("Use --retrospective for the approved hypothetical month-end cutoff; actual availability is unknown")
    config = load_config(root)
    frozen_path = root / "docs/m02_freeze_manifest.json"
    frozen = json.loads(frozen_path.read_text(encoding="utf-8"))
    # Verify frozen inputs/code without rerunning the M02 scientific tests.
    for relative, item in frozen["release"]["files"].items():
        data = (root / relative).read_bytes()
        if item["mode"] == "text_lf":
            data = data.replace(b"\r\n", b"\n")
        elif item["mode"] == "json_without_generation_time":
            value = json.loads(data)
            value.pop("generated_at_utc", None)
            data = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8")
        if hashlib.sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(f"Frozen M02 input/code changed: {relative}")
    source_path = project_path(config, "drought_monthly", root, "outputs")
    source_hash = digest(source_path)
    source = read_drought_monthly(source_path)
    rain_reference = fit_rain_reference(calendar_input(source), str(config["spi"]["reference_start"]), str(config["spi"]["reference_end"]))
    audit = build_supervised(source, rain_reference, config["splits"])
    validate_temporal_rows(audit)
    model_rows = audit.loc[audit.split.ne("outside_period")].reset_index(drop=True)
    reports = project_path(config, "reports", root) / "supervised"
    reports.mkdir(parents=True, exist_ok=True)
    folder = project_path(config, "processed", root)
    recipe = dict(schema=SCHEMA_VERSION, source_sha256=source_hash, freeze_sha256=digest(frozen_path),
                  feature_code_sha256=hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                  features=FEATURES, splits={k: {x: str(y) for x, y in v.items()} for k, v in config["splits"].items()},
                  reference=[str(config["spi"]["reference_start"]), str(config["spi"]["reference_end"])],
                  availability="approved retrospective nominal month-end; actual dates unknown")
    dataset_version = SCHEMA_VERSION + "-" + hashlib.sha256(json.dumps(recipe, sort_keys=True).encode()).hexdigest()[:16]
    model_rows["dataset_version"] = dataset_version
    outputs = {"supervised_monthly": dict(path="data/processed/supervised_monthly.csv",
                                         sha256=export_unchanged(folder / "supervised_monthly.csv", model_rows))}
    split_report = {}
    for name in ("train", "validation", "test"):
        candidates = model_rows.loc[model_rows.split.eq(name)]
        selected = candidates.loc[candidates.eligible].reset_index(drop=True)
        path = folder / f"supervised_{name}.csv"
        outputs[name] = dict(path=path.relative_to(root).as_posix(), sha256=export_unchanged(path, selected))
        pd.testing.assert_frame_equal(selected[FEATURES + [TARGET]], pd.read_csv(path)[FEATURES + [TARGET]])
        split_report[name] = dict(candidates=len(candidates), usable=len(selected), excluded=len(candidates)-len(selected),
                                  target_start=selected.target_month.min() if len(selected) else None,
                                  target_end=selected.target_month.max() if len(selected) else None,
                                  feature_start=selected.feature_month.min() if len(selected) else None,
                                  feature_end=selected.feature_month.max() if len(selected) else None)
    # A seal of content/feature specification, not protection against inspecting test labels.
    seal = dict(dataset_version=dataset_version, recipe=recipe, outputs=outputs)
    seal_path = reports / "dataset_manifest.json"
    if seal_path.exists() and json.loads(seal_path.read_text(encoding="utf-8")) != seal:
        raise ValueError("Supervised/test manifest differs; existing seal left untouched")
    tracked_seal = root / "docs/m03_01_dataset_manifest.json"
    if tracked_seal.exists() and json.loads(tracked_seal.read_text(encoding="utf-8")) != seal:
        raise ValueError("Versioned supervised/test manifest differs; review explicitly")
    seal_path.write_text(json.dumps(seal, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not tracked_seal.exists():
        tracked_seal.write_text(json.dumps(seal, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    audit.to_csv(reports / "candidate_audit.csv", index=False)
    rain_reference.to_csv(reports / "rain_reference.csv")
    assert digest(source_path) == source_hash
    report = dict(generated_at_utc=datetime.now(timezone.utc).isoformat(), status="PASS", dataset_version=dataset_version,
                  features=FEATURES, target=TARGET, input_sha256=source_hash, calibration_id=frozen["release"]["calibration_id"],
                  availability=recipe["availability"], operational_validation=False,
                  reference_only_anomaly=True, model_rows=len(model_rows), splits=split_report,
                  excluded_outside_target_period=int(audit.split.eq("outside_period").sum()),
                  candidate_rows=len(audit), missing_target_months=audit.loc[audit[TARGET].isna(), "target_month"].tolist(),
                  missing_input_rows=int(audit[FEATURES].isna().any(axis=1).sum()),
                  outputs=outputs, no_fitted_ml_preprocessing=True, no_model_trained=True,
                  warnings=["Small monthly sample; overlapping SPI windows are dependent", "No operational data-publication dates verified",
                            "Keep review flags and target-derived columns out of X; no quality-based exclusions",
                            "No metrics or hyperparameter selection on test; frozen test content is not access-controlled",
                            "Reference-period rows supply context only, not training targets"])
    (reports / "summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retrospective", action="store_true")
    args = parser.parse_args()
    print(json.dumps(prepare_supervised(retrospective=args.retrospective), ensure_ascii=False, indent=2))
