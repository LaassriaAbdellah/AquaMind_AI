"""Reference-only SPI fit diagnostics and provenance audit; never alter scores."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.stats import gamma, goodness_of_fit, kstest, norm

from aquamind.config import PROJECT_ROOT, load_config, project_path
from aquamind.data.eda import MONTHS, style
from aquamind.data.prepare_raw import verify_file
from aquamind.features.spi import accumulate_rainfall, transform_spi3


MC_SAMPLES = 499
SEED = 20261218


def holm_adjust(pvalues: np.ndarray) -> np.ndarray:
    """Holm family-wise adjusted p-values for the twelve diagnostic screens."""
    pvalues = np.asarray(pvalues, dtype=float)
    order = np.argsort(pvalues)
    adjusted = np.empty(len(pvalues))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(pvalues[order] * np.arange(len(pvalues), 0, -1)))
    return adjusted


def fit_diagnostic(values: np.ndarray, parameters: dict, month: int,
                   mc_samples: int = MC_SAMPLES) -> dict:
    """AD parametric bootstrap refits unknown shape/scale in every simulation."""
    positive = np.asarray(values)[np.asarray(values) > 0]
    if parameters["status"] != "ok" or len(positive) < 3:
        raise ValueError("Cannot validate a failed or insufficient positive Gamma reference")
    shape, _, scale = gamma.fit(positive, floc=0)
    if not np.allclose([shape, scale], [parameters["shape"], parameters["scale"]], rtol=1e-10, atol=1e-12):
        raise ValueError("Reference refit differs from saved calibration")
    result = goodness_of_fit(gamma, positive, known_params={"loc": 0}, statistic="ad",
                             n_mc_samples=mc_samples, rng=np.random.default_rng(SEED + month))
    spi = norm.ppf(np.clip(parameters["zero_probability"] + (1 - parameters["zero_probability"]) * gamma.cdf(values, shape, scale=scale), 1e-10, 1 - 1e-10))
    return dict(calendar_month=month, n_valid=len(values), n_positive=len(positive),
                zeros=int(np.count_nonzero(np.asarray(values) == 0)), shape=float(shape), scale=float(scale),
                reference_min_mm=float(np.min(values)), reference_max_mm=float(np.max(values)),
                reference_mean_mm=float(np.mean(values)), reference_std_mm=float(np.std(values, ddof=1)),
                ks_distance=float(kstest(positive, gamma.cdf, args=(shape, 0, scale)).statistic),
                ad_statistic=float(result.statistic), ad_bootstrap_p=float(result.pvalue),
                bootstrap_samples=mc_samples, bootstrap_mc_se_approx=float(np.sqrt(result.pvalue * (1 - result.pvalue) / (mc_samples + 1))),
                reference_spi_mean=float(np.mean(spi)), reference_spi_std=float(np.std(spi, ddof=1)))


def extreme_diagnostic(value: float, spi: float, reference: np.ndarray, parameters: dict) -> dict:
    """Stable-tail numerical check and leave-one-reference-year-out sensitivity."""
    q, shape, scale = (parameters[k] for k in ("zero_probability", "shape", "scale"))
    cdf = float(q + (1 - q) * gamma.cdf(value, shape, scale=scale))
    sf = float((1 - q) * gamma.sf(value, shape, scale=scale))
    stable_spi = float(norm.isf(sf) if spi >= 0 else norm.ppf(cdf))
    loo = []
    for index in range(len(reference)):
        remaining = np.delete(reference, index)
        positive = remaining[remaining > 0]
        if len(positive) < 3 or np.ptp(positive) == 0:
            continue
        a, _, s = gamma.fit(positive, floc=0)
        zero_mass = float(np.mean(remaining == 0))
        probability = zero_mass + (1 - zero_mass) * gamma.cdf(value, a, scale=s)
        upper = (1 - zero_mass) * gamma.sf(value, a, scale=s)
        score = norm.isf(upper) if spi >= 0 else norm.ppf(probability)
        if np.isfinite(score):
            loo.append(float(score))
    return dict(rain_3m_mm=value, spi3=spi, stable_tail_spi=stable_spi,
                numerical_difference=abs(stable_spi - spi), fitted_lower_tail=cdf, fitted_upper_tail=sf,
                reference_n=len(reference), reference_min_mm=float(np.min(reference)),
                reference_max_mm=float(np.max(reference)), reference_mean_mm=float(np.mean(reference)),
                ratio_to_reference_mean=float(value / np.mean(reference)),
                reference_values_at_or_below=int(np.count_nonzero(reference <= value)),
                reference_values_at_or_above=int(np.count_nonzero(reference >= value)),
                empirical_resolution=1 / (len(reference) + 1),
                leave_one_out_spi_min=min(loo) if loo else None,
                leave_one_out_spi_max=max(loo) if loo else None,
                note="LOO is a reference-only sensitivity range, not a confidence interval; saved fit and scores unchanged")


def validation_figures(reference: pd.DataFrame, calibration: dict, scores: pd.DataFrame,
                       extremes: list[dict]) -> dict[str, go.Figure]:
    dates = pd.to_datetime(reference["month"])
    hist = make_subplots(rows=3, cols=4, subplot_titles=MONTHS, vertical_spacing=.13)
    qq = make_subplots(rows=3, cols=4, subplot_titles=MONTHS, vertical_spacing=.13)
    for month in range(1, 13):
        values = reference.loc[dates.dt.month.eq(month), "rain_3m_mm"].dropna().to_numpy()
        p = calibration["parameters"][str(month)]
        row, col = (month - 1) // 4 + 1, (month - 1) % 4 + 1
        x = np.linspace(max(.001, values.min() / 5), values.max() * 1.15, 180)
        hist.add_trace(go.Histogram(x=values, histnorm="probability density", nbinsx=7, marker_color="#93c5fd", name="Référence", showlegend=month == 1), row=row, col=col)
        hist.add_trace(go.Scatter(x=x, y=gamma.pdf(x, p["shape"], scale=p["scale"]), line=dict(color="#0f766e", width=2), name="Gamma figée", showlegend=month == 1), row=row, col=col)
        observed = np.sort(values)
        theoretical = gamma.ppf((np.arange(len(values)) + .5) / len(values), p["shape"], scale=p["scale"])
        qq.add_trace(go.Scatter(x=theoretical, y=observed, mode="markers", marker=dict(color="#2563eb", size=5), name="Référence", showlegend=month == 1), row=row, col=col)
        limits = [0, float(max(observed.max(), theoretical.max()))]
        qq.add_trace(go.Scatter(x=limits, y=limits, line=dict(color="#64748b", dash="dot"), showlegend=False), row=row, col=col)
        hist.update_xaxes(title_text="Cumul 3 mois (mm)", row=row, col=col)
        qq.update_xaxes(title_text="Quantile Gamma (mm)", row=row, col=col)
        qq.update_yaxes(title_text="Observé (mm)", row=row, col=col)
    style(hist, "Douze Gamma · histogrammes des cumuls de référence<br><sup>1981–2010 seulement · 29/30 valeurs par panneau · q=0 dans les données présentes</sup>", 1050)
    style(qq, "Douze ajustements · diagrammes quantile–quantile<br><sup>Points proches de la diagonale : cohérence centrale ; extrémités peu documentées avec 29/30 ans</sup>", 1050)
    timeline = go.Figure(go.Scatter(x=scores["month"], y=scores["spi3"], name="SPI-3 calculé", line=dict(color="#2563eb", width=1.5), connectgaps=False))
    timeline.add_hline(y=0, line_color="#64748b")
    timeline.add_vrect(x0="1981-01-01", x1="2010-12-31", fillcolor="#0f766e", opacity=.08, line_width=0)
    for record in extremes:
        timeline.add_trace(go.Scatter(x=[record["month"]], y=[record["spi3"]], mode="markers+text", text=[f"{record['month'][:7]} : {record['spi3']:+.3f}"], textposition="top center", marker=dict(color="#ea580c", size=9), showlegend=False))
    timeline.update_yaxes(title_text="SPI-3 · sans unité")
    style(timeline, "SPI-3 rétrospectif et extrêmes conservés<br><sup>Calibration figée 1981–2010 (zone colorée) · indice météorologique, pas volume de barrage</sup>", 520)
    tails = make_subplots(rows=1, cols=2, subplot_titles=[f"{e['month'][:7]} · SPI {e['spi3']:+.3f}" for e in extremes])
    for col, record in enumerate(extremes, 1):
        month = int(record["month"][5:7])
        p = calibration["parameters"][str(month)]
        values = np.sort(reference.loc[dates.dt.month.eq(month), "rain_3m_mm"].dropna())
        x = np.linspace(.001, max(values.max(), record["rain_3m_mm"]) * 1.1, 400)
        dry = record["spi3"] < 0
        model = gamma.cdf(x, p["shape"], scale=p["scale"]) if dry else gamma.sf(x, p["shape"], scale=p["scale"])
        empirical = (np.arange(len(values)) + 1) / (len(values) + 1)
        if not dry:
            empirical = 1 - empirical
        tails.add_trace(go.Scatter(x=x, y=model, line=dict(color="#0f766e"), name="Queue Gamma", showlegend=col == 1), row=1, col=col)
        tails.add_trace(go.Scatter(x=values, y=empirical, mode="markers", name="Positions empiriques", marker_color="#2563eb", showlegend=col == 1), row=1, col=col)
        tail = record["fitted_lower_tail"] if dry else record["fitted_upper_tail"]
        tails.add_trace(go.Scatter(x=[record["rain_3m_mm"]], y=[tail], mode="markers", marker=dict(color="#ea580c", size=11, symbol="diamond"), name="Extrême", showlegend=col == 1), row=1, col=col)
        tails.update_xaxes(title_text="Cumul 3 mois (mm)", row=1, col=col)
        tails.update_yaxes(type="log", title_text="CDF basse" if dry else "Survie haute", row=1, col=col)
    style(tails, "Queues de distribution · modèle et information empirique<br><sup>Échelle logarithmique · 1/(n+1) ≈ 0,03 : la rareté extrême dépasse la résolution des 29/30 références</sup>", 570)
    return {"reference_histograms": hist, "reference_qq": qq, "spi_timeline": timeline, "extreme_tails": tails}


def validate_spi_climatology(root: Path = PROJECT_ROOT, mc_samples: int = MC_SAMPLES) -> dict:
    config = load_config(root)
    folder = project_path(config, "reports", root) / "spi3"
    calibration_path = folder / "calibration.json"
    original_calibration_bytes = calibration_path.read_bytes()
    calibration = json.loads(original_calibration_bytes)
    monthly_path = project_path(config, "climate_monthly", root, "outputs")
    monthly = pd.read_csv(monthly_path)
    summary = json.loads((folder / "implementation_summary.json").read_text(encoding="utf-8"))
    if hashlib.sha256(monthly_path.read_bytes()).hexdigest() != summary["input_sha256"]:
        raise ValueError("Monthly input changed since M02-01")
    dates = pd.to_datetime(monthly["month"])
    reference_input = monthly.loc[dates.between(pd.Timestamp(calibration["reference_start"]), pd.Timestamp(calibration["reference_end"]))]
    reference = accumulate_rainfall(reference_input)
    if hashlib.sha256(reference.to_csv(index=False).encode()).hexdigest() != calibration["reference_data_sha256"]:
        raise ValueError("Reference accumulation hash changed")
    if calibration["reference_start"] != "1981-01-01" or calibration["reference_end"] != "2010-12-01":
        raise ValueError("This validation requires the unchanged 1981-2010 reference")
    scores = transform_spi3(monthly, calibration)
    prior = pd.read_csv(folder / "implementation_values.csv", keep_default_na=False, na_values={name: [""] for name in ("rain_mm", "rain_3m_mm", "spi3")})
    pd.testing.assert_frame_equal(scores, prior, check_dtype=False)
    ref_dates = pd.to_datetime(reference["month"])
    diagnostics = pd.DataFrame([fit_diagnostic(reference.loc[ref_dates.dt.month.eq(m), "rain_3m_mm"].dropna().to_numpy(), calibration["parameters"][str(m)], m, mc_samples) for m in range(1, 13)])
    diagnostics["ad_holm_p"] = holm_adjust(diagnostics["ad_bootstrap_p"].to_numpy())
    diagnostics["screening_reject_5pct"] = diagnostics["ad_holm_p"] < .05
    extremes = []
    inventory = json.loads((root / "docs/input_inventory.json").read_text(encoding="utf-8"))
    nasa_sources = {}
    for item in inventory["files"]:
        if Path(item["path"]).name.startswith("nasa_"):
            path = project_path(config, "raw", root) / Path(item["path"]).name
            verify_file(path, item["bytes"], item["sha256"])
            data = pd.read_csv(path)
            data["date"] = pd.to_datetime(data["date"].astype(str), format="%Y%m%d")
            nasa_sources[path.name] = data
    for index in (scores["spi3"].idxmin(), scores["spi3"].idxmax()):
        row = scores.loc[index]
        end = pd.Timestamp(row["month"])
        start = end - pd.DateOffset(months=2)
        values = reference.loc[ref_dates.dt.month.eq(end.month), "rain_3m_mm"].dropna().to_numpy()
        record = dict(month=row["month"], **extreme_diagnostic(float(row["rain_3m_mm"]), float(row["spi3"]), values, calibration["parameters"][str(end.month)]))
        window = monthly.loc[pd.to_datetime(monthly["month"]).between(start, end)]
        record["monthly_components"] = window[["month", "rain_mm", "rain_coverage"]].to_dict("records")
        audit = {}
        for name, source in nasa_sources.items():
            days = source.loc[source["date"].between(start, end + pd.offsets.MonthEnd(0))]
            expected_days = len(pd.date_range(start, end + pd.offsets.MonthEnd(0)))
            if len(days) != expected_days:
                audit[name] = dict(status="outside_source_coverage", rows=len(days))
                continue
            total = float(days["PRECTOTCORR"].sum())
            top = days.loc[days["PRECTOTCORR"].idxmax()]
            audit[name] = dict(status="checked", days=len(days), rain_sum_mm=total,
                               matches_accumulation=bool(np.isclose(total, record["rain_3m_mm"], atol=1e-8, rtol=0)),
                               max_daily_rain_mm=float(top["PRECTOTCORR"]), max_daily_rain_date=top["date"].date().isoformat())
            if not audit[name]["matches_accumulation"]:
                raise ValueError("Raw precipitation does not reproduce extreme window")
        record["raw_source_audit"] = audit
        extremes.append(record)
    destination = folder / "validation"
    destination.mkdir(parents=True, exist_ok=True)
    diagnostics.to_csv(destination / "gamma_diagnostics.csv", index=False)
    figures = validation_figures(reference, calibration, scores, extremes)
    for name, fig in figures.items():
        fig.write_html(destination / f"{name}.html", include_plotlyjs="directory", full_html=True)
    report = dict(generated_at_utc=datetime.now(timezone.utc).isoformat(), calibration_id=calibration["calibration_id"],
                  reference="1981-2010 unchanged", seed=SEED, bootstrap_samples=mc_samples,
                  simulation_label="SCÉNARIO FICTIF STATISTIQUE : bootstrap Gamma, distinct des observations",
                  ad_min_raw_p=float(diagnostics["ad_bootstrap_p"].min()),
                  ad_min_holm_p=float(diagnostics["ad_holm_p"].min()),
                  raw_reject_months=diagnostics.loc[diagnostics["ad_bootstrap_p"] < .05, "calendar_month"].tolist(),
                  holm_reject_months=diagnostics.loc[diagnostics["screening_reject_5pct"], "calendar_month"].tolist(),
                  reference_spi_mean_range=[float(diagnostics["reference_spi_mean"].min()), float(diagnostics["reference_spi_mean"].max())],
                  reference_spi_std_range=[float(diagnostics["reference_spi_std"].min()), float(diagnostics["reference_spi_std"].max())],
                  extremes=extremes, external_validation="Not performed; NASA overlap is the same gridded source, not independent truth",
                  limitations=["29/30 annual samples per ending month", "Bootstrap assumes independent reference years; possible dependence not modeled",
                               "Non-rejection is not proof of Gamma adequacy", "Tail probabilities are model quantities, not validated return periods or predictions",
                               "No distribution or reference selected using 2011-2024 values", "LOO sensitivity is not a confidence interval"],
                  calibration_sha256=hashlib.sha256(original_calibration_bytes).hexdigest(), calibration_unchanged=True,
                  scores_unchanged=True)
    if calibration_path.read_bytes() != original_calibration_bytes:
        raise ValueError("Calibration was modified during diagnostic run")
    (destination / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    html = "<!doctype html><html lang='fr'><meta charset='utf-8'><title>SPI-3 — validation climatologique</title><style>body{font:16px Arial;color:#172b4d;background:#f3f6fb;padding:30px}main{max-width:1400px;margin:auto}article{background:white;border-radius:12px;padding:22px;margin:22px 0}iframe{width:100%;border:0}td,th{padding:7px;border-bottom:1px solid #ddd}</style><main><h1>SPI-3 · validation de la référence 1981–2010</h1><p>Une maille NASA proche de Marrakech. Paramètres et extrêmes inchangés. Pas de validation externe ni de période de retour certifiée.</p>"
    html += "<article><h2>Douze diagnostics Gamma</h2>" + diagnostics.round(4).to_html(index=False) + f"<p>Anderson–Darling : bootstrap paramétrique avec réajustement, {mc_samples} simulations par mois ; correction de Holm sur 12 mois. SCÉNARIO FICTIF STATISTIQUE : seules les réplications de diagnostic sont simulées, les pluies et scores présentés sont issus des données. Une absence de rejet ne prouve pas l'adéquation des queues.</p></article>"
    for name, fig in figures.items():
        html += f"<article><iframe title='{name}' src='{name}.html' height='{fig.layout.height + 30}'></iframe></article>"
    html += "</main></html>"
    (destination / "index.html").write_text(html, encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(validate_spi_climatology(), ensure_ascii=False, indent=2))
