"""Small deterministic candidate comparison using train and validation only."""

from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from aquamind.config import PROJECT_ROOT
from aquamind.features.supervised import FEATURES, TARGET


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def persistence(frame: pd.DataFrame) -> np.ndarray:
    return frame["spi3_t"].to_numpy(dtype=float)


def fit_monthly_climatology(train: pd.DataFrame) -> dict[int, float]:
    grouped = train.groupby(pd.to_datetime(train.target_month).dt.month)[TARGET].mean()
    if set(grouped.index) != set(range(1, 13)):
        raise ValueError("Climatology requires all twelve training target months")
    return {int(month): float(value) for month, value in grouped.items()}


def predict_climatology(frame: pd.DataFrame, monthly_means: dict[int, float]) -> np.ndarray:
    return pd.to_datetime(frame.target_month).dt.month.map(monthly_means).to_numpy(dtype=float)


def make_ridge(alpha: float) -> Pipeline:
    if alpha <= 0:
        raise ValueError("Ridge alpha must be positive")
    return Pipeline([("scale", StandardScaler()), ("ridge", Ridge(alpha=alpha, solver="svd", fit_intercept=True))])


def regression_scores(truth, predicted) -> dict:
    truth, predicted = np.asarray(truth, dtype=float), np.asarray(predicted, dtype=float)
    if truth.ndim != 1 or truth.shape != predicted.shape or len(truth) == 0 or not np.isfinite([truth, predicted]).all():
        raise ValueError("Expected equal nonempty finite regression vectors")
    return dict(mae=float(mean_absolute_error(truth, predicted)), rmse=float(root_mean_squared_error(truth, predicted)))


def select_candidate(metrics: pd.DataFrame) -> str:
    """Select on validation only; recorded deterministic tie-breaking."""
    best_mae = metrics.validation_mae.min()
    tied = metrics.loc[metrics.validation_mae.le(best_mae + 1e-12)]
    best_rmse = tied.validation_rmse.min()
    tied = tied.loc[tied.validation_rmse.le(best_rmse + 1e-12)].copy()
    tied["preference"] = tied.family.map({"persistence": 0, "monthly_train_climatology": 1, "ridge": 2})
    return tied.sort_values(["preference", "alpha"], ascending=[True, False], na_position="last").iloc[0].model_id


def compare_candidates(train: pd.DataFrame, validation: pd.DataFrame, alphas: list[float]) -> tuple:
    """All learned objects are fit on train; validation is transform/predict only."""
    x_train, x_validation = train[FEATURES], validation[FEATURES]
    if not np.isfinite(x_train.to_numpy()).all() or not np.isfinite(x_validation.to_numpy()).all():
        raise ValueError("Missing/nonfinite X; no implicit imputation is allowed")
    means = fit_monthly_climatology(train)
    metrics, predictions, diagnostics = [], [], {}

    def record(model_id, family, alpha, pred_train, pred_validation):
        train_scores = regression_scores(train[TARGET], pred_train)
        validation_scores = regression_scores(validation[TARGET], pred_validation)
        metrics.append(dict(model_id=model_id, family=family, alpha=alpha, train_n=len(train), validation_n=len(validation),
                            train_mae=train_scores["mae"], train_rmse=train_scores["rmse"],
                            validation_mae=validation_scores["mae"], validation_rmse=validation_scores["rmse"]))
        predictions.append(pd.DataFrame({"target_month": validation.target_month.to_numpy(), "model_id": model_id,
                                         "observed_spi3": validation[TARGET].to_numpy(), "predicted_spi3": pred_validation}))

    record("persistence", "persistence", np.nan, persistence(train), persistence(validation))
    record("monthly_train_climatology", "monthly_train_climatology", np.nan,
           predict_climatology(train, means), predict_climatology(validation, means))
    for alpha in alphas:
        model_id = f"ridge_alpha_{alpha:g}"
        pipeline = make_ridge(alpha)
        pipeline.fit(x_train, train[TARGET])
        record(model_id, "ridge", alpha, pipeline.predict(x_train), pipeline.predict(x_validation))
        scaler, ridge = pipeline.named_steps["scale"], pipeline.named_steps["ridge"]
        diagnostics[model_id] = dict(alpha=alpha, scaler_n_seen=int(scaler.n_samples_seen_),
                                     scaler_mean=scaler.mean_.tolist(), scaler_scale=scaler.scale_.tolist(),
                                     standardized_coefficients=dict(zip(FEATURES, ridge.coef_.tolist())), intercept=float(ridge.intercept_))
    return pd.DataFrame(metrics), pd.concat(predictions, ignore_index=True), dict(monthly_means=means, ridge=diagnostics)


def read_development_split(root: Path, name: str, manifest: dict) -> pd.DataFrame:
    """Refuse test/global table loading in the M03-02 data access path."""
    if name not in ("train", "validation"):
        raise ValueError("M03-02 only permits train/validation loading")
    spec = manifest["outputs"][name]
    path = root / spec["path"]
    if path.name != f"supervised_{name}.csv" or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Unexpected split path")
    if sha256(path) != spec["sha256"]:
        raise ValueError(f"Sealed {name} content changed")
    frame = pd.read_csv(path)
    bounds = manifest["recipe"]["splits"][name]
    if not frame.split.eq(name).all() or not frame.target_month.between(bounds["start"], bounds["end"]).all():
        raise ValueError("Target split mismatch")
    if frame.target_month.duplicated().any() or not frame.target_month.is_monotonic_increasing:
        raise ValueError("Expected unique chronological targets")
    if not pd.to_datetime(frame.feature_max_date).le(pd.to_datetime(frame.nominal_issue_date)).all() or not pd.to_datetime(frame.nominal_issue_date).lt(pd.to_datetime(frame.target_month)).all():
        raise ValueError("Invalid nominal chronology")
    return frame


def run_selection(root: Path = PROJECT_ROOT) -> dict:
    root = root.resolve()
    manifest_path = root / "docs/m03_01_dataset_manifest.json"
    config_path = root / "configs/training.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    protocol = json.loads(config_path.read_text(encoding="utf-8"))
    if manifest["recipe"]["features"] != FEATURES:
        raise ValueError("Frozen X allowlist changed")
    feature_code = (root / "src/aquamind/features/supervised.py").read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(feature_code).hexdigest() != manifest["recipe"]["feature_code_sha256"]:
        raise ValueError("Frozen feature code changed")
    if (protocol["ridge_alphas"] != [1., 10., 100.] or protocol["ridge_solver"] != "svd" or protocol["refit_before_test"]):
        raise ValueError("Protocol change requires explicit review")
    # Test integrity only: hash bytes, never parse its features or labels.
    test_spec = manifest["outputs"]["test"]
    test_path = root / test_spec["path"]
    test_hash_before = sha256(test_path)
    if test_hash_before != test_spec["sha256"]:
        raise ValueError("Sealed test bytes changed")
    train = read_development_split(root, "train", manifest)
    validation = read_development_split(root, "validation", manifest)
    if train.target_month.max() >= validation.target_month.min():
        raise ValueError("Train and validation targets overlap")
    metrics, predictions, diagnostics = compare_candidates(train, validation, protocol["ridge_alphas"])
    chosen = select_candidate(metrics)
    best_baseline = select_candidate(metrics.loc[metrics.family.ne("ridge")])
    best_ridge = select_candidate(metrics.loc[metrics.family.eq("ridge")])
    selected_row = metrics.set_index("model_id").loc[chosen]
    base_mae = float(metrics.set_index("model_id").loc[best_baseline, "validation_mae"])
    ridge_mae = float(metrics.set_index("model_id").loc[best_ridge, "validation_mae"])
    selection = dict(protocol_version=protocol["protocol_version"], dataset_version=manifest["dataset_version"],
                     manifest_sha256=sha256(manifest_path), protocol_sha256=sha256(config_path),
                     model_code_sha256=hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                     sklearn_version=version("scikit-learn"), features=FEATURES,
                     selected_model=chosen, selected_family=selected_row.family,
                     selected_alpha=float(selected_row.alpha) if pd.notna(selected_row.alpha) else None,
                     best_baseline=best_baseline, best_ridge=best_ridge,
                     ridge_relative_mae_gain_vs_best_baseline=1-ridge_mae/base_mae,
                     primary_metric="validation_mae", secondary_metric="validation_rmse",
                     fit_scope="train targets 2011-2018 only", refit_train_validation=False,
                     selection_scope="validation targets 2019-2021 only; not evidence of test performance",
                     test_sha256=test_hash_before, test_labels_loaded=False, test_predictions_computed=False,
                     test_evaluation_count=0, metrics=metrics.replace({np.nan: None}).to_dict("records"))
    locked = root / "docs/m03_02_selection.json"
    if locked.exists() and json.loads(locked.read_text(encoding="utf-8")) != selection:
        raise ValueError("Selection changed; existing decision left untouched for explicit review")
    if sha256(test_path) != test_hash_before:
        raise ValueError("Test changed during selection")
    directory = root / "artifacts/reports/model_selection"
    directory.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(directory / "candidate_metrics.csv", index=False)
    predictions.to_csv(directory / "validation_predictions.csv", index=False)
    (directory / "fit_diagnostics.json").write_text(json.dumps(diagnostics, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if not locked.exists():
        locked.write_text(json.dumps(selection, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    figure = go.Figure()
    observed = predictions.loc[predictions.model_id.eq("persistence")]
    figure.add_trace(go.Scatter(x=observed.target_month, y=observed.observed_spi3, name="SPI-3 observé", line=dict(color="#0f172a", width=3)))
    for model_id, color in [("persistence", "#64748b"), (best_ridge, "#0f766e")]:
        rows = predictions.loc[predictions.model_id.eq(model_id)]
        figure.add_trace(go.Scatter(x=rows.target_month, y=rows.predicted_spi3, name=model_id, line=dict(color=color, width=2)))
    figure.add_hline(y=-1, line_dash="dot", line_color="#c2410c")
    figure.update_layout(template="plotly_white", title="Validation 2019–2021 · SPI-3 à un mois<br><sup>Fits 2011–2018 seulement · coupure rétrospective théorique · aucun test évalué</sup>",
                         xaxis_title="Mois cible", yaxis_title="SPI-3 (sans unité)", height=550, font=dict(family="Arial", size=14), legend=dict(orientation="h"))
    figure.write_html(directory / "validation_predictions.html", include_plotlyjs="directory", full_html=True)
    report = dict(selection, generated_at_utc=datetime.now(timezone.utc).isoformat(),
                  train_rows=len(train), validation_rows=len(validation),
                  warnings=["36 validation targets used for selecting three Ridge strengths; selection optimism remains",
                            "Serial dependence and only eight training years; no superiority significance claimed",
                            "Retrospective nominal availability only; M02 scientific reservations remain",
                            "No uncertainty/probability estimate or test metric computed; no production estimator serialized"])
    (directory / "summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(run_selection(), indent=2, ensure_ascii=False))
