"""Frozen linear inference and export of archived retrospective predictions; no fit."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from aquamind.config import PROJECT_ROOT
from aquamind.features.supervised import FEATURES, validate_temporal_rows


def fingerprint(value: dict) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def load_model(path: Path) -> dict:
    """Read plain JSON; validate its schema, numerical parameters and content ID."""
    model = json.loads(path.read_text(encoding="utf-8"))
    identity = dict(model)
    version = identity.pop("model_version")
    if version != "ridge-spi3-v1-" + fingerprint(identity)[:16]:
        raise ValueError("Model content/version mismatch")
    if (model["schema"] != "linear-spi3-v1" or model["features"] != FEATURES
            or model["alpha"] != 1 or model["reference"] != ["1981-01-01", "2010-12-01"]):
        raise ValueError("Unsupported model recipe")
    for key in ("mean", "scale", "coefficients"):
        values = np.asarray(model[key], dtype=float)
        if values.shape != (len(FEATURES),) or not np.isfinite(values).all():
            raise ValueError(f"Invalid model {key}")
    if np.any(np.asarray(model["scale"]) <= 0) or not np.isfinite(model["intercept"]):
        raise ValueError("Invalid scale/intercept")
    return model


def predict(frame: pd.DataFrame, model: dict) -> np.ndarray:
    """Predict SPI(t+1) from explicit finite X and a validated nominal clock.

    Missing/unavailable inputs raise ValueError; no imputation, clipping, fit or
    automatic feature selection. Extra outcome/quality columns are ignored.
    """
    metadata = ["grid_id", "feature_month", "feature_max_date", "nominal_issue_date",
                "actual_issue_date", "target_month"]
    if frame.empty or not frame.columns.is_unique or not set(FEATURES + metadata).issubset(frame):
        raise ValueError("Required inference features/metadata unavailable")
    if frame.grid_id.isna().any() or not frame.grid_id.eq(model["grid_id"]).all():
        raise ValueError("Unsupported grid")
    for column in FEATURES:
        if not pd.api.types.is_numeric_dtype(frame[column]) or pd.api.types.is_bool_dtype(frame[column]):
            raise ValueError(f"Expected numeric feature: {column}")
    x = frame[FEATURES].to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(x).all():
        raise ValueError("Missing or nonfinite inputs; prediction unavailable")
    for column in ("feature_month", "feature_max_date", "nominal_issue_date", "target_month"):
        dates = pd.to_datetime(frame[column], format="%Y-%m-%d", errors="coerce")
        if dates.isna().any() or not frame[column].str.fullmatch(r"\d{4}-\d{2}-\d{2}").all():
            raise ValueError("Expected ISO calendar dates")
        if column in ("feature_month", "target_month") and not dates.dt.is_month_start.all():
            raise ValueError("Expected calendar month start")
    expected = (pd.to_datetime(frame.feature_month) + pd.offsets.MonthEnd(0)).dt.strftime("%Y-%m-%d")
    if not frame.feature_max_date.eq(expected).all() or not frame.nominal_issue_date.eq(expected).all():
        raise ValueError("Expected theoretical month-end cutoff")
    validate_temporal_rows(frame)
    result = ((x - np.asarray(model["mean"])) / np.asarray(model["scale"])) @ np.asarray(model["coefficients"]) + model["intercept"]
    if not np.isfinite(result).all():
        raise ValueError("Nonfinite prediction")
    return result


def package_model(root: Path = PROJECT_ROOT) -> dict:
    """Serialize archived train-only parameters; check equivalence on validation X.

    No estimator is constructed or fitted; no test features or labels are read.
    """
    def read(relative: str) -> dict:
        return json.loads((root / relative).read_text(encoding="utf-8"))

    decision = read("docs/m03_02_selection.json")
    result = read("docs/m03_03_test_result.json")
    manifest = read("docs/m03_01_dataset_manifest.json")
    frozen = read("docs/m02_freeze_manifest.json")["release"]
    source_metadata = read("data/processed/drought_monthly.metadata.json")
    source_sha = hashlib.sha256((root / "data/processed/drought_monthly.csv").read_bytes()).hexdigest()
    if source_sha != frozen["csv_sha256"] or source_sha != source_metadata["csv_sha256"]:
        raise ValueError("Frozen source changed")
    diagnostics_path = root / "artifacts/reports/model_selection/fit_diagnostics.json"
    params = read("artifacts/reports/model_selection/fit_diagnostics.json")["ridge"]["ridge_alpha_1"]
    if (decision["selected_model"] != "ridge_alpha_1" or decision["features"] != FEATURES
            or result["recommendation_for_M03_04"] != "ridge_alpha_1"
            or params["alpha"] != 1 or params["scaler_n_seen"] != 96):
        raise ValueError("Archived selection/fit mismatch")
    decision_sha = hashlib.sha256((root / "docs/m03_02_selection.json").read_bytes()).hexdigest()
    if decision_sha != result["receipt"]["identity"]["decision_sha256"]:
        raise ValueError("Selection decision changed")
    validation_path = root / manifest["outputs"]["validation"]["path"]
    if hashlib.sha256(validation_path.read_bytes()).hexdigest() != manifest["outputs"]["validation"]["sha256"]:
        raise ValueError("Validation input changed")
    validation = pd.read_csv(validation_path, keep_default_na=False)
    reference_path = root / "artifacts/reports/supervised/rain_reference.csv"
    reference = pd.read_csv(reference_path)
    model = dict(schema="linear-spi3-v1", model_id="ridge_alpha_1", alpha=1.0,
                 features=FEATURES, mean=params["scaler_mean"], scale=params["scaler_scale"],
                 coefficients=[params["standardized_coefficients"][name] for name in FEATURES],
                 intercept=params["intercept"], grid_id=validation.grid_id.iloc[0],
                 train_n=96, fit_scope=decision["fit_scope"], train_target_period=["2011-01-01", "2018-12-01"],
                 reference=manifest["recipe"]["reference"],
                 rain_reference=reference.to_dict(orient="records"),
                 calibration_id=frozen["calibration_id"],
                 dataset_version=manifest["dataset_version"],
                 last_available_source_date=max(item["period_end"] for item in source_metadata["source_records"]),
                 operational_validation=False,
                 availability="unknown_retrospective_assumption", imputation="none", clipping="none",
                 provenance=dict(selection_sha256=decision_sha,
                                 archived_fit_sha256=hashlib.sha256(diagnostics_path.read_bytes()).hexdigest(),
                                 training_sklearn_version=decision["sklearn_version"],
                                 source_sha256=source_sha,
                                 feature_code_sha256=manifest["recipe"]["feature_code_sha256"],
                                 test_predictions_sha256=result["receipt"]["predictions_sha256"]))
    model["model_version"] = "ridge-spi3-v1-" + fingerprint(model)[:16]
    predicted = predict(validation, model)
    cached = pd.read_csv(root / "artifacts/reports/model_selection/validation_predictions.csv")
    cached = cached.loc[cached.model_id.eq("ridge_alpha_1")]
    if not cached.target_month.tolist() == validation.target_month.tolist():
        raise ValueError("Validation dates mismatch")
    if not np.allclose(predicted, cached.predicted_spi3, rtol=0, atol=1e-12):
        raise ValueError("Archived coefficients do not reproduce validation predictions")
    path = root / "configs/frozen_model.json"
    data = (json.dumps(model, indent=2, allow_nan=False) + "\n").encode("utf-8")
    if path.exists() and path.read_bytes() != data:
        raise ValueError("Frozen model differs; version explicitly")
    path.write_bytes(data)
    load_model(path)
    return dict(model_version=model["model_version"], validation_rows=len(validation),
                max_prediction_difference=float(np.max(np.abs(predicted - cached.predicted_spi3))), fit_calls=0)


def export_forecast(root: Path = PROJECT_ROOT) -> dict:
    """Export the existing 36 test predictions, never recompute or evaluate them."""
    model_path = root / "configs/frozen_model.json"
    model = load_model(model_path)
    cache_path = root / "artifacts/reports/final_evaluation/test_predictions.csv"
    receipt = json.loads((root / "docs/m03_03_test_result.json").read_text(encoding="utf-8"))["receipt"]
    digest = hashlib.sha256(cache_path.read_bytes()).hexdigest()
    if digest != receipt["predictions_sha256"] or receipt["test_evaluation_count"] != 1:
        raise ValueError("Archived evaluation identity changed")
    cache = pd.read_csv(cache_path)
    forecast = cache.loc[cache.model_id.eq(model["model_id"])].copy()
    if len(forecast) != 36 or forecast.duplicated(["grid_id", "target_month"]).any():
        raise ValueError("Expected 36 unique archived predictions")
    forecast["issue_date"] = ""
    forecast["horizon_months"] = 1
    forecast["spi3_pred"] = forecast.predicted_spi3
    forecast["kind"] = "retrospective_prediction"
    forecast["model_version"] = model["model_version"]
    forecast["dataset_version"] = model["dataset_version"]
    forecast["calibration_id"] = model["calibration_id"]
    forecast["availability_status"] = "unknown_retrospective_assumption"
    forecast["operational_validation"] = False
    forecast["drought_recall_test"] = 0.25
    # Quality is a post-hoc annotation; never used to alter predictions.
    forecast["quality_status"] = "retrospective_review_flags_not_input_filters"
    output = root / "data/processed/forecast.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    data = forecast.to_csv(index=False, lineterminator="\n").encode("utf-8")
    if output.exists() and output.read_bytes() != data:
        raise ValueError("Existing forecast differs; version explicitly")
    output.write_bytes(data)
    local_model = root / "artifacts/models/frozen_model.json"
    local_model.parent.mkdir(parents=True, exist_ok=True)
    if local_model.exists() and local_model.read_bytes() != model_path.read_bytes():
        raise ValueError("Existing model differs; version explicitly")
    local_model.write_bytes(model_path.read_bytes())
    return dict(status="PASS", model_version=model["model_version"], rows=len(forecast),
                forecast_sha256=hashlib.sha256(data).hexdigest(), predictions_sha256=digest,
                test_evaluation_count=1, fit_calls=0, last_available_source_date=model["last_available_source_date"],
                last_prediction_target=forecast.target_month.max(), operational_validation=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", action="store_true", help="Package existing fit diagnostics; never fit")
    args = parser.parse_args()
    if args.package:
        print(json.dumps(package_model(), indent=2))
    print(json.dumps(export_forecast(), indent=2))
