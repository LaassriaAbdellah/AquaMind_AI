"""Monthly aggregation and descriptive EDA, separate from notebook presentation."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from aquamind.config import PROJECT_ROOT, load_config, project_path
from aquamind.data.contracts import validate_climate_daily, validate_dam_observation


MONTHS = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
BLUE, ORANGE, TEAL = "#2563eb", "#ea580c", "#0f766e"


def aggregate_monthly(daily: pd.DataFrame) -> pd.DataFrame:
    """Return complete monthly rain totals/temperature means; never impute."""
    validate_climate_daily(daily)
    if daily.empty:
        raise ValueError("No daily weather observations")
    rows = []
    for grid_id, group in daily.groupby("grid_id"):
        group = group.copy().set_index(pd.to_datetime(group["date"]))
        first = group.index.min().to_period("M").start_time
        last = group.index.max().to_period("M").end_time.normalize()
        days = pd.date_range(first, last, freq="D")
        values = group.reindex(days)
        notes = values.get("quality_notes", pd.Series("", index=days)).astype("string").fillna("")
        conflict = notes.str.contains("overlap_conflict", regex=False)
        rain = values["rain_mm"].where((values["rain_mm"] >= 0) & ~conflict)
        temp = values["temp_c"].where(values["temp_c"].between(-90, 60) & ~conflict)
        for month in pd.date_range(first, last.replace(day=1), freq="MS"):
            idx = pd.date_range(month, periods=month.days_in_month)
            rain_count, temp_count = int(rain.loc[idx].count()), int(temp.loc[idx].count())
            rain_complete, temp_complete = rain_count == len(idx), temp_count == len(idx)
            rows.append(dict(grid_id=grid_id, month=month.strftime("%Y-%m-%d"),
                             rain_mm=float(rain.loc[idx].sum()) if rain_complete else np.nan,
                             temp_c=float(temp.loc[idx].mean()) if temp_complete else np.nan,
                             expected_days=len(idx), observed_days=int(group.index.isin(idx).sum()),
                             rain_valid_days=rain_count, temp_valid_days=temp_count,
                             rain_coverage=rain_count / len(idx), temp_coverage=temp_count / len(idx),
                             rain_quality_flag="ok" if rain_complete else "missing",
                             temp_quality_flag="ok" if temp_complete else "missing",
                             quality_flag="ok" if rain_complete and temp_complete else "missing",
                             source_id="nasa_power_daily", time_standard="LST"))
    return pd.DataFrame(rows).sort_values(["grid_id", "month"]).reset_index(drop=True)


def annual_summary(monthly: pd.DataFrame) -> pd.DataFrame:
    data = monthly.assign(year=pd.to_datetime(monthly["month"]).dt.year)
    records = []
    for (grid, year), group in data.groupby(["grid_id", "year"]):
        full_rain = len(group) == 12 and group["rain_mm"].notna().all()
        full_temp = len(group) == 12 and group["temp_c"].notna().all()
        records.append(dict(grid_id=grid, year=int(year),
                            rain_mm=float(group["rain_mm"].sum()) if full_rain else np.nan,
                            temp_c=float((group["temp_c"] * group["expected_days"]).sum() / group["expected_days"].sum()) if full_temp else np.nan))
    return pd.DataFrame(records)


def dam_summary(dams: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for dam_id, group in dams.sort_values("date").groupby("dam_id"):
        first, last = group.iloc[0], group.iloc[-1]
        rows.append(dict(dam_id=dam_id, dam_name_source=first["dam_name_source"],
                         first_date=first["date"], last_date=last["date"],
                         first_reserve_Mm3=float(first["reserve_Mm3"]), last_reserve_Mm3=float(last["reserve_Mm3"]),
                         change_Mm3=float(last["reserve_Mm3"] - first["reserve_Mm3"]),
                         first_fill_pct=float(first["fill_pct"]), last_fill_pct=float(last["fill_pct"])))
    return pd.DataFrame(rows)


def style(fig: go.Figure, title: str, height: int = 560) -> go.Figure:
    fig.update_layout(title=dict(text=title, font=dict(size=21)), template="plotly_white", height=height,
                      font=dict(family="Arial, sans-serif", size=13, color="#172b4d"),
                      paper_bgcolor="white", plot_bgcolor="white", margin=dict(l=65, r=40, t=100, b=65),
                      legend=dict(orientation="h", y=1.08), hovermode="x unified")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#e5eaf2", zeroline=False)
    return fig


def make_figures(daily, monthly, annual, seasonal, dams) -> dict[str, go.Figure]:
    annual_fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.13)
    annual_fig.add_trace(go.Bar(x=annual["year"], y=annual["rain_mm"], name="Pluie annuelle", marker_color=BLUE), row=1, col=1)
    annual_fig.add_trace(go.Scatter(x=annual["year"], y=annual["temp_c"], name="Température annuelle", line=dict(color=ORANGE, width=2)), row=2, col=1)
    for variable, row, color in (("rain_mm", 1, BLUE), ("temp_c", 2, ORANGE)):
        valid = annual.dropna(subset=[variable])
        slope, intercept = np.polyfit(valid["year"], valid[variable], 1)
        annual_fig.add_trace(go.Scatter(x=valid["year"], y=intercept + slope * valid["year"],
                                        name="Tendance linéaire pluie" if variable == "rain_mm" else "Tendance linéaire température",
                                        line=dict(color=color, dash="dot")), row=row, col=1)
    annual_fig.update_yaxes(title_text="Pluie (mm/an)", row=1, col=1)
    annual_fig.update_yaxes(title_text="Température (°C)", row=2, col=1)
    annual_fig.update_xaxes(title_text="Année", row=2, col=1)
    style(annual_fig, "Marrakech · 44 années de météo sur une maille NASA<br><sup>1981–2024 · droites descriptives, sans attribution causale ni test de significativité</sup>", 650)

    seasons = make_subplots(specs=[[{"secondary_y": True}]])
    seasons.add_trace(go.Bar(x=MONTHS, y=seasonal["rain_mm"], name="Pluie mensuelle moyenne", marker_color=BLUE), secondary_y=False)
    seasons.add_trace(go.Scatter(x=MONTHS, y=seasonal["temp_c"], name="Température moyenne", mode="lines+markers", line=dict(color=ORANGE, width=3)), secondary_y=True)
    seasons.update_yaxes(title_text="Pluie (mm/mois)", secondary_y=False)
    seasons.update_yaxes(title_text="Température (°C)", secondary_y=True)
    style(seasons, "Saisonnalité · climat de référence 1981–2010<br><sup>Moyennes de 30 mois par mois calendaire · une maille, pas tout le bassin</sup>")

    reserves = go.Figure()
    dates = pd.date_range(dams["date"].min(), dams["date"].max())
    palette = [BLUE, TEAL, ORANGE, "#7c3aed", "#be185d"]
    for color, (_, group) in zip(palette, dams.groupby("dam_id")):
        values = group.set_index(pd.to_datetime(group["date"]))["reserve_Mm3"].reindex(dates)
        reserves.add_trace(go.Scatter(x=dates, y=values, mode="lines", name=group.iloc[0]["dam_name_source"],
                                     connectgaps=False, line=dict(color=color, width=2.5)))
    reserves.add_vrect(x0="2026-11-07 12:00", x1="2026-11-08 12:00", fillcolor="#f59e0b", opacity=.18, line_width=0)
    reserves.add_annotation(x="2026-11-08", y=1, yref="paper", text="8 nov. absent", showarrow=False, yshift=15)
    reserves.update_yaxes(title_text="Réserve observée (Mm³)")
    reserves.update_xaxes(title_text="Date d'observation · 2026")
    style(reserves, "Cinq barrages du Tensift · réserves observées<br><sup>Août–novembre 2026 · données ABH Tensift / ODbL · aucune interpolation</sup>", 600)
    reserves.update_layout(legend=dict(orientation="h", y=-.2), margin=dict(b=145))

    weather_vars = ["rain_mm", "temp_c", "temp_min_c", "temp_max_c", "rh_pct", "wind_ms", "solar_mj_m2_day"]
    weather = daily.assign(year=pd.to_datetime(daily["date"]).dt.year)
    missing = weather.groupby("year")[weather_vars].agg(lambda s: 100 * s.isna().mean())
    dam_missing = dams.pivot(index="date", columns="dam_name_source", values="reserve_Mm3")
    dam_missing.index = pd.to_datetime(dam_missing.index)
    dam_missing = dam_missing.reindex(dates)
    coverage = make_subplots(rows=2, cols=1, vertical_spacing=.25,
                             subplot_titles=("Météo · % de valeurs absentes par année", "Barrages · jours sans réserve observée"))
    coverage.add_trace(go.Heatmap(x=missing.index, y=weather_vars, z=missing.T.to_numpy(),
                                  colorscale=[[0, "#d1fae5"], [1, "#b45309"]], zmin=0, zmax=100,
                                  colorbar=dict(title="% absents", len=.4, y=.83), hovertemplate="%{y} · %{x}<br>%{z:.1f}% absents<extra></extra>"), row=1, col=1)
    coverage.add_trace(go.Heatmap(x=dates, y=dam_missing.columns, z=dam_missing.isna().T.to_numpy(dtype=int),
                                  colorscale=[[0, "#d1fae5"], [1, "#b45309"]], zmin=0, zmax=1, showscale=False,
                                  hovertemplate="%{y} · %{x}<br>Absence (1=oui) : %{z}<extra></extra>"), row=2, col=1)
    style(coverage, "Qualité et couverture · deux périodes distinctes<br><sup>Les variables supplémentaires avant 2000 ne sont pas fournies, pas imputées</sup>", 800)
    coverage.update_layout(margin=dict(l=240))
    return {"annual_weather": annual_fig, "reference_seasonality": seasons,
            "dam_reserves": reserves, "data_coverage": coverage}


def run_eda(root: Path = PROJECT_ROOT) -> dict:
    config = load_config(root)
    daily_path, dam_path = (project_path(config, name, root, "outputs") for name in ("climate_daily", "dam_observation"))
    # Reuse normalization reports; refuse EDA on changed prepared input bytes.
    reports = project_path(config, "reports", root)
    for path, report_name in ((daily_path, "weather_normalization.json"), (dam_path, "dam_normalization.json")):
        prior = json.loads((reports / report_name).read_text(encoding="utf-8"))
        if hashlib.sha256(path.read_bytes()).hexdigest() != prior["output_sha256"]:
            raise ValueError("Prepared input differs from its normalization report: " + path.name)
    daily, dams = pd.read_csv(daily_path), pd.read_csv(dam_path)
    validate_climate_daily(daily)
    validate_dam_observation(dams)
    monthly = aggregate_monthly(daily)
    annual = annual_summary(monthly)
    dates = pd.to_datetime(monthly["month"])
    reference = monthly.loc[dates.between(pd.Timestamp(config["spi"]["reference_start"]), pd.Timestamp(config["spi"]["reference_end"]))]
    seasonal = reference.assign(calendar_month=pd.to_datetime(reference["month"]).dt.month).groupby("calendar_month")[["rain_mm", "temp_c"]].mean().reindex(range(1, 13))
    dam_stats = dam_summary(dams)
    folder = reports / "eda"
    folder.mkdir(parents=True, exist_ok=True)
    destination = project_path(config, "climate_monthly", root, "outputs")
    destination.parent.mkdir(parents=True, exist_ok=True)
    monthly.to_csv(destination, index=False)
    pd.testing.assert_frame_equal(monthly, pd.read_csv(destination), check_dtype=False)
    annual.to_csv(folder / "annual_weather.csv", index=False)
    seasonal.to_csv(folder / "reference_seasonality.csv")
    dam_stats.to_csv(folder / "dam_changes.csv", index=False)
    description = daily[["rain_mm", "temp_c", "temp_min_c", "temp_max_c", "rh_pct", "wind_ms", "solar_mj_m2_day"]].describe(percentiles=[.05, .5, .95]).T
    description.to_csv(folder / "daily_descriptive_statistics.csv")
    figures = make_figures(daily, monthly, annual, seasonal, dams)
    for name, fig in figures.items():
        fig.write_html(folder / (name + ".html"), include_plotlyjs="directory", full_html=True)
    dam_calendar = pd.date_range(dams["date"].min(), dams["date"].max()).strftime("%Y-%m-%d")
    missing_dam_dates = {dam_id: dam_calendar.difference(group["date"]).tolist() for dam_id, group in dams.groupby("dam_id")}
    summary = dict(generated_at_utc=datetime.now(timezone.utc).isoformat(), status="PASS",
                   daily_rows=len(daily), monthly_rows=len(monthly), complete_months=int(monthly["quality_flag"].eq("ok").sum()),
                   annual_rows=len(annual), mean_annual_rain_mm=float(annual["rain_mm"].mean()),
                   min_rain_year=int(annual.loc[annual["rain_mm"].idxmin(), "year"]),
                   min_annual_rain_mm=float(annual["rain_mm"].min()),
                   max_rain_year=int(annual.loc[annual["rain_mm"].idxmax(), "year"]),
                   max_annual_rain_mm=float(annual["rain_mm"].max()),
                   mean_daily_temp_c=float(daily["temp_c"].mean()),
                   descriptive_temp_slope_c_per_decade=float(np.polyfit(annual["year"], annual["temp_c"], 1)[0] * 10),
                   descriptive_rain_slope_mm_per_decade=float(np.polyfit(annual["year"], annual["rain_mm"], 1)[0] * 10),
                   reference_wettest_month=int(seasonal["rain_mm"].idxmax()),
                   reference_driest_month=int(seasonal["rain_mm"].idxmin()),
                   reference_month_counts={str(k): int(v) for k, v in reference.assign(calendar_month=pd.to_datetime(reference["month"]).dt.month).groupby("calendar_month")["rain_mm"].count().items()},
                   reference_oct_apr_rain_share=float(seasonal.loc[[10,11,12,1,2,3,4], "rain_mm"].sum() / seasonal["rain_mm"].sum()),
                   dry_day_fraction=float(daily["rain_mm"].eq(0).mean()),
                   rainy_day_p95_mm=float(daily.loc[daily["rain_mm"] > 0, "rain_mm"].quantile(.95)),
                   dam_changes=dam_stats.to_dict("records"),
                   dam_missing_dates=missing_dam_dates, dam_observed_rows=len(dams),
                   total_first_reserve_Mm3=float(dam_stats["first_reserve_Mm3"].sum()),
                   total_last_reserve_Mm3=float(dam_stats["last_reserve_Mm3"].sum()),
                   total_reserve_change_Mm3=float(dam_stats["change_Mm3"].sum()),
                   input_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (daily_path, dam_path)},
                   monthly_sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                   limitations=["One Marrakech grid point", "Dam series only Aug-Nov 2026; no contemporaneous weather join",
                                "Descriptive slopes only; no significance/causal attribution or forecast", "No SPI fitted in M01",
                                "Full-period EDA is not a fitted ML transformation or a basis for test-set tuning"])
    (folder / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    qa = dict(status="PASS", input_hashes=summary["input_hashes"],
              prior_weather_checks=json.loads((reports / "weather_normalization.json").read_text(encoding="utf-8"))["output"],
              prior_dam_checks=json.loads((reports / "dam_normalization.json").read_text(encoding="utf-8"))["output"],
              monthly_quality_counts={str(k): int(v) for k,v in monthly["quality_flag"].value_counts().items()},
              monthly_missing_values={col: int(monthly[col].isna().sum()) for col in ("rain_mm", "temp_c")},
              reference_month_counts=summary["reference_month_counts"],
              dam_missing_dates=missing_dam_dates,
              note="Prior normalization evidence reused after prepared-input hash equality; no raw ingestion rerun")
    (folder / "data_quality.json").write_text(json.dumps(qa, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    content = """<!doctype html><html lang='fr'><meta charset='utf-8'><title>AquaMind AI — EDA M01</title>
    <style>body{font:16px Arial;color:#172b4d;background:#f3f6fb;margin:0;padding:40px}main{max-width:1250px;margin:auto}h1{font-size:36px}article{background:white;padding:24px;border-radius:12px;margin:24px 0}iframe{border:0;width:100%}p{line-height:1.6}table{border-collapse:collapse}td,th{padding:10px;border-bottom:1px solid #ddd}</style><main>
    <h1>AquaMind AI · Données, saisons et réserves</h1><p>EDA descriptive M01 · NASA POWER, une maille Marrakech (1981–2024) ; ABH Tensift / ODbL (août–novembre 2026). Périodes distinctes. Aucun SPI ni modèle entraîné.</p>"""
    content += f"<article><b>{len(monthly)} mois complets · {len(dams)} observations barrage–jour</b><p>Les mois incomplets ne produisent pas de total de pluie. Les courbes de barrages laissent le 8 novembre absent.</p></article>"
    content += "<article><h2>Statistiques quotidiennes</h2>" + description.round(2).to_html() + "</article>"
    for name, fig in figures.items():
        content += f"<article><iframe title='{name}' src='{name}.html' height='{fig.layout.height + 30}'></iframe></article>"
    content += "<article><h2>Évolution des réserves</h2>" + dam_stats.round(3).to_html(index=False) + "<p>Variation entre première et dernière observation seulement : aucune attribution à la pluie, aux prélèvements ou aux lâchers sans données correspondantes.</p></article></main></html>"
    (folder / "index.html").write_text(content, encoding="utf-8")
    return dict(summary=summary, monthly=monthly, annual=annual, seasonal=seasonal,
                dam_stats=dam_stats, description=description, figures=figures)


if __name__ == "__main__":
    result = run_eda()
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    print("PASS: data/processed/climate_monthly.csv; artifacts/reports/eda/index.html")
