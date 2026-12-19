"""Authorized one-time final test, immutable predictions and descriptive diagnostics."""

import argparse
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from aquamind.config import PROJECT_ROOT
from aquamind.features.drought import read_drought_monthly
from aquamind.features.supervised import FEATURES, TARGET
from aquamind.models.selection import (sha256, persistence, fit_monthly_climatology,
                                     predict_climatology, make_ridge, regression_scores,
                                     read_development_split)


def diagnostic_scores(truth, predicted) -> dict:
    truth, predicted = np.asarray(truth, float), np.asarray(predicted, float)
    if not len(truth):
        return dict(n=0, mae=None, rmse=None, bias=None, drought_n=0, predicted_drought_n=0,
                    tn=0, fp=0, fn=0, tp=0, precision=None, recall=None, f1=None)
    scores = regression_scores(truth, predicted)
    actual, forecast = truth <= -1, predicted <= -1
    tn, fp = int((~actual & ~forecast).sum()), int((~actual & forecast).sum())
    fn, tp = int((actual & ~forecast).sum()), int((actual & forecast).sum())
    return dict(n=len(truth), **scores, bias=float((predicted-truth).mean()),
                drought_n=int(actual.sum()), predicted_drought_n=int(forecast.sum()), tn=tn, fp=fp, fn=fn, tp=tp,
                precision=tp/(tp+fp) if tp+fp else None, recall=tp/(tp+fn) if tp+fn else None,
                f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)


def predict_frozen_models(train: pd.DataFrame, test: pd.DataFrame) -> pd.DataFrame:
    """Exactly alpha=1, train-only standardization; test y is never passed to fit."""
    pipeline = make_ridge(1.)
    pipeline.fit(train[FEATURES], train[TARGET])
    means = fit_monthly_climatology(train)
    forecasts = {"persistence": persistence(test), "monthly_train_climatology": predict_climatology(test, means),
                 "ridge_alpha_1": pipeline.predict(test[FEATURES])}
    frames = []
    for model_id, predicted in forecasts.items():
        frame = test[["grid_id", "feature_month", "nominal_issue_date", "target_month"]].copy()
        frame["model_id"], frame["observed_spi3"], frame["predicted_spi3"] = model_id, test[TARGET].to_numpy(), predicted
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


def annotate_quality(predictions: pd.DataFrame, source: pd.DataFrame) -> pd.DataFrame:
    """Retrospective annotations for diagnosis only, added after predictions."""
    source = source.set_index("month")
    result = predictions.copy()
    if not result.target_month.isin(source.index).all():
        raise ValueError("Missing target quality provenance")
    result["target_quality_flag"] = result.target_month.map(source.quality_flag)
    result["target_confirmation_required"] = result.target_month.map(source.independent_confirmation_required).astype(bool)
    result["target_reviewed_event"] = result.target_month.map(source.reviewed_event_in_window).astype(bool)
    result["feature_any_suspect"] = False
    for lag in range(3):
        months = (pd.to_datetime(result.feature_month) - pd.DateOffset(months=lag)).dt.strftime("%Y-%m-%d")
        if not months.isin(source.index).all():
            raise ValueError("Missing feature quality provenance")
        result["feature_any_suspect"] |= months.map(source.quality_flag).eq("suspect")
    return result


def cached_predictions(directory: Path, identity: dict, producer=None) -> tuple[pd.DataFrame, dict]:
    """First call stores predictions; subsequent calls cannot invoke producer."""
    directory.mkdir(parents=True, exist_ok=True)
    receipt_path, prediction_path = directory / "evaluation_receipt.json", directory / "test_predictions.csv"
    if receipt_path.exists():
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        if receipt["identity"] != identity or sha256(prediction_path) != receipt["predictions_sha256"]:
            raise ValueError("Frozen evaluation differs; no automatic re-evaluation")
        return pd.read_csv(prediction_path), receipt
    if prediction_path.exists():
        raise ValueError("Orphan predictions exist: review, never silently evaluate again")
    if producer is None:
        raise ValueError("Initial test evaluation requires explicit --evaluate authorization")
    predictions = producer()
    predictions.to_csv(prediction_path, index=False, lineterminator="\n")
    receipt = dict(identity=identity, evaluated_at_utc=datetime.now(timezone.utc).isoformat(),
                   test_evaluation_count=1, predictions_sha256=sha256(prediction_path))
    receipt_path.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return pd.read_csv(prediction_path), receipt


def analyze_predictions(predictions: pd.DataFrame) -> tuple:
    ledger = predictions.copy()
    ledger["error"] = ledger.predicted_spi3 - ledger.observed_spi3
    ledger["absolute_error"], ledger["squared_error"] = ledger.error.abs(), ledger.error**2
    months = pd.to_datetime(ledger.target_month).dt.month
    ledger["season"] = months.map({12:"DJF",1:"DJF",2:"DJF",3:"MAM",4:"MAM",5:"MAM",6:"JJA",7:"JJA",8:"JJA",9:"SON",10:"SON",11:"SON"})
    metrics, groups = [], []
    for model_id, frame in ledger.groupby("model_id", sort=False):
        metrics.append(dict(model_id=model_id, **diagnostic_scores(frame.observed_spi3, frame.predicted_spi3)))
        masks = {"drought": frame.observed_spi3.le(-1), "non_drought": frame.observed_spi3.gt(-1),
                 "extreme_dry": frame.observed_spi3.le(-2), "extreme_wet": frame.observed_spi3.ge(2),
                 "target_suspect": frame.target_quality_flag.eq("suspect"), "target_ok": frame.target_quality_flag.eq("ok"),
                 "target_confirmation": frame.target_confirmation_required,
                 "reviewed_rain_window": frame.target_reviewed_event,
                 "feature_suspect": frame.feature_any_suspect, "feature_no_suspect": ~frame.feature_any_suspect}
        masks.update({f"season_{s}": frame.season.eq(s) for s in ("DJF", "MAM", "JJA", "SON")})
        for label, mask in masks.items():
            subset = frame.loc[mask]
            groups.append(dict(model_id=model_id, group=label, **diagnostic_scores(subset.observed_spi3, subset.predicted_spi3),
                               absolute_error_share=float(subset.absolute_error.sum()/frame.absolute_error.sum()) if frame.absolute_error.sum() else None,
                               squared_error_share=float(subset.squared_error.sum()/frame.squared_error.sum()) if frame.squared_error.sum() else None))
    return pd.DataFrame(metrics), pd.DataFrame(groups), ledger


def evaluation_figures(ledger, metrics, groups) -> dict:
    colors = {"persistence":"#64748b", "monthly_train_climatology":"#a16207", "ridge_alpha_1":"#0f766e"}
    ridge = ledger.loc[ledger.model_id.eq("ridge_alpha_1")]
    timeline = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.12,
                             subplot_titles=["SPI-3 observé et prévisions figées", "Résidus (prévision − observation)"])
    timeline.add_trace(go.Scatter(x=ridge.target_month, y=ridge.observed_spi3, name="Observé", line=dict(color="#0f172a", width=3)), row=1, col=1)
    scatter = go.Figure()
    confusion = make_subplots(rows=1, cols=3, subplot_titles=list(colors))
    for index, (model_id, color) in enumerate(colors.items(), 1):
        frame = ledger.loc[ledger.model_id.eq(model_id)]
        timeline.add_trace(go.Scatter(x=frame.target_month, y=frame.predicted_spi3, name=model_id, line=dict(color=color)), row=1, col=1)
        timeline.add_trace(go.Scatter(x=frame.target_month, y=frame.error, name=model_id, showlegend=False, line=dict(color=color)), row=2, col=1)
        scatter.add_trace(go.Scatter(x=frame.observed_spi3, y=frame.predicted_spi3, mode="markers", name=model_id,
                                    text=frame.target_month, marker=dict(color=color, size=8), hovertemplate="%{text}<br>Observé %{x:.3f}<br>Prévu %{y:.3f}<extra>%{fullData.name}</extra>"))
        score = metrics.loc[metrics.model_id.eq(model_id)].iloc[0]
        counts = [[score.tn, score.fp], [score.fn, score.tp]]
        confusion.add_trace(go.Heatmap(z=counts, x=["Prévu non-sec", "Prévu sec"], y=["Observé non-sec", "Observé sec"],
                                       text=counts, texttemplate="%{text}", colorscale="Blues", showscale=False, zmin=0, zmax=int(metrics.n.max())), row=1, col=index)
    confusion.update_yaxes(autorange="reversed")
    timeline.add_hline(y=-1, line_dash="dot", line_color="#c2410c", row=1, col=1)
    timeline.add_hline(y=0, line_color="#64748b", row=2, col=1)
    limits = [float(ledger[["observed_spi3", "predicted_spi3"]].min().min())-.3,
              float(ledger[["observed_spi3", "predicted_spi3"]].max().max())+.3]
    scatter.add_trace(go.Scatter(x=limits, y=limits, name="Prévision parfaite", line=dict(color="#94a3b8", dash="dot")))
    scatter.update_xaxes(title_text="SPI-3 observé")
    scatter.update_yaxes(title_text="SPI-3 prévu")
    contributions = make_subplots(rows=1, cols=2, subplot_titles=["MAE conditionnelle · effectifs explicites", "Part de l'erreur quadratique totale"])
    for model_id, color in colors.items():
        subset = groups.loc[groups.model_id.eq(model_id) & groups.group.isin(["target_ok", "target_suspect"])]
        labels = [f"{row.group} (n={row.n})" for row in subset.itertuples()]
        contributions.add_trace(go.Bar(x=labels, y=subset.mae, name=model_id, marker_color=color), row=1, col=1)
        contributions.add_trace(go.Bar(x=labels, y=subset.squared_error_share*100, name=model_id, marker_color=color, showlegend=False), row=1, col=2)
    figures = {"test_timeline":timeline, "observed_vs_predicted":scatter, "drought_confusion":confusion, "quality_contributions":contributions}
    titles = {"test_timeline":"Test 2022–2024 · prévisions à un mois et erreurs",
              "observed_vs_predicted":"Test · amplitude des extrêmes et régression vers la moyenne",
              "drought_confusion":"Sécheresse mensuelle · seuil observé et prévu SPI ≤ −1",
              "quality_contributions":"Qualité des cibles · diagnostics descriptifs, aucune exclusion"}
    for name, fig in figures.items():
        fig.update_layout(template="plotly_white", title=titles[name]+"<br><sup>36 cibles conservées · entraînement 2011–2018 seul · coupure théorique, pas disponibilité opérationnelle</sup>",
                          font=dict(family="Arial", size=13), height=720 if name=="test_timeline" else 520,
                          legend=dict(orientation="h", y=-.2), margin=dict(t=100, b=110))
    return figures


def run_evaluation(root: Path = PROJECT_ROOT, *, evaluate: bool = False) -> dict:
    root = root.resolve()
    decision_path, dataset_path = root/"docs/m03_02_selection.json", root/"docs/m03_01_dataset_manifest.json"
    decision = json.loads(decision_path.read_text(encoding="utf-8"))
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    protocol_path = root/"configs/evaluation.json"
    protocol = json.loads(protocol_path.read_text(encoding="utf-8"))
    import hashlib
    for path, expected, normalized in [(dataset_path, decision["manifest_sha256"], False),
                                       (root/"configs/training.json", decision["protocol_sha256"], False),
                                       (root/"src/aquamind/models/selection.py", decision["model_code_sha256"], True),
                                       (root/"src/aquamind/features/supervised.py", dataset["recipe"]["feature_code_sha256"], True)]:
        content = path.read_bytes().replace(b"\r\n", b"\n") if normalized else path.read_bytes()
        if hashlib.sha256(content).hexdigest() != expected:
            raise ValueError(f"Frozen decision dependency changed: {path.name}")
    if decision["selected_model"] != "ridge_alpha_1" or decision["selected_alpha"] != 1 or decision["refit_train_validation"]:
        raise ValueError("Only frozen alpha=1 train-only evaluation is supported")
    if protocol["drought_threshold"] != -1 or protocol["extreme_absolute_threshold"] != 2:
        raise ValueError("Fixed diagnostic thresholds changed")
    if version("scikit-learn") != decision["sklearn_version"] or decision["features"] != FEATURES:
        raise ValueError("Runtime or features changed")
    test_path = root/dataset["outputs"]["test"]["path"]
    source_path = root/"data/processed/drought_monthly.csv"
    if sha256(test_path) != decision["test_sha256"] or sha256(source_path) != dataset["recipe"]["source_sha256"]:
        raise ValueError("Test or quality source changed")
    identity = dict(decision_sha256=sha256(decision_path), evaluation_protocol_sha256=sha256(protocol_path),
                    train_sha256=dataset["outputs"]["train"]["sha256"], test_sha256=decision["test_sha256"],
                    quality_source_sha256=sha256(source_path), selected_model="ridge_alpha_1", alpha=1., fit_scope="train only")
    directory = root/"artifacts/reports/final_evaluation"

    def producer():
        train = read_development_split(root, "train", dataset)
        test = pd.read_csv(test_path)
        expected = pd.date_range("2022-01-01", "2024-12-01", freq="MS").strftime("%Y-%m-%d").tolist()
        if test.target_month.tolist() != expected or not test.split.eq("test").all() or len(train) != 96:
            raise ValueError("Unexpected test dates/train count")
        if not np.isfinite(test[FEATURES+[TARGET]].to_numpy()).all():
            raise ValueError("Missing/nonfinite test values: no exclusion or imputation")
        if not pd.to_datetime(test.feature_max_date).le(pd.to_datetime(test.nominal_issue_date)).all() or not pd.to_datetime(test.nominal_issue_date).lt(pd.to_datetime(test.target_month)).all():
            raise ValueError("Invalid nominal test chronology")
        result = predict_frozen_models(train, test)
        return annotate_quality(result, read_drought_monthly(source_path))

    predictions, receipt = cached_predictions(directory, identity, producer if evaluate else None)
    metrics, groups, ledger = analyze_predictions(predictions)
    metrics.to_csv(directory/"test_metrics.csv", index=False)
    groups.to_csv(directory/"group_metrics.csv", index=False)
    ledger.to_csv(directory/"error_ledger.csv", index=False)
    extremes = ledger.loc[ledger.observed_spi3.abs().ge(2)]
    extremes.to_csv(directory/"extreme_cases.csv", index=False)
    ledger.loc[ledger.model_id.eq("ridge_alpha_1")].nlargest(5, "absolute_error").to_csv(directory/"largest_ridge_errors.csv", index=False)
    figures = evaluation_figures(ledger, metrics, groups)
    for name, figure in figures.items():
        figure.write_html(directory/f"{name}.html", include_plotlyjs="directory", full_html=True)
    html = "<!doctype html><html lang='fr'><meta charset='utf-8'><title>AquaMind · test final</title><style>body{font:16px Arial;background:#f3f6fb;color:#172b4d;padding:28px}main{max-width:1450px;margin:auto}article{background:white;border-radius:12px;padding:22px;margin:22px 0}iframe{width:100%;border:0}td,th{padding:8px;border-bottom:1px solid #ddd}</style><main><h1>SPI-3 · évaluation finale 2022–2024</h1><p>Alpha=1 figé avant test · entraînement 2011–2018 seul · 36 dates identiques, aucune exclusion · pas d'optimisation ni d'intervalle/probabilité validé.</p>"
    html += "<article>"+metrics.round(4).to_html(index=False)+"</article>"
    for name, figure in figures.items():
        html += f"<article><iframe title='{name}' src='{name}.html' height='{figure.layout.height+30}'></iframe></article>"
    (directory/"index.html").write_text(html+"</main></html>", encoding="utf-8")
    indexed = metrics.set_index("model_id")
    ridge_mae = float(indexed.loc["ridge_alpha_1", "mae"])
    baseline = indexed.loc[["persistence", "monthly_train_climatology"], "mae"].idxmin()
    best_mae = float(indexed.loc[baseline, "mae"])
    recommended = "ridge_alpha_1" if ridge_mae < best_mae else baseline
    fixed_result = dict(receipt=receipt, metrics=metrics.replace({np.nan:None}).to_dict("records"),
                        ridge_gain_vs_persistence=1-ridge_mae/float(indexed.loc["persistence", "mae"]),
                        recommendation_for_M03_04=recommended,
                        recommendation_rule="Full-test MAE comparison mandated by roadmap; fallback only, no model/hyperparameter tuning",
                        scientific_scope="Retrospective single-grid test; descriptive subgroups are not causal influence estimates",
                        uncertainty="No validated prediction interval or probability; 36 dependent validation/test months, only 3 test years",
                        classification_threshold=-1., no_test_tuning=True)
    locked = root/"docs/m03_03_test_result.json"
    if locked.exists() and json.loads(locked.read_text(encoding="utf-8")) != fixed_result:
        raise ValueError("Recorded final result differs; review without re-evaluating test")
    if not locked.exists():
        locked.write_text(json.dumps(fixed_result, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")
    report = dict(fixed_result, report_generated_at_utc=datetime.now(timezone.utc).isoformat(),
                  analysis_code_sha256=sha256(Path(__file__)),
                  groups=groups.replace({np.nan:None}).to_dict("records"))
    (directory/"summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")
    if sha256(test_path) != identity["test_sha256"] or sha256(decision_path) != identity["decision_sha256"]:
        raise ValueError("Test or decision modified during report")
    return fixed_result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evaluate", action="store_true", help="Authorize first test evaluation; existing cache is always reused")
    args = parser.parse_args()
    print(json.dumps(run_evaluation(evaluate=args.evaluate), indent=2, ensure_ascii=False))
