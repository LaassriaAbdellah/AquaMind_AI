"""Plotly figures for the dashboard; pure functions of the loaded tables."""

import pandas as pd
import plotly.graph_objects as go

from aquamind.dashboard.data import dam_series, missing_dam_dates

INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
OBSERVED, PREDICTED, BASELINE = "#257de0", "#f47230", "#00b894"
WET, DRY = "#257de0", "#dc3c3d"
# Fixed by dam, so filtering never repaints the remaining series.
DAM_COLORS = {
    "abou_el_abess_sebti": "#257de0",
    "lalla_takerkoust": "#f47230",
    "mohamed_ben_slimane_el_jazouli": "#00b894",
    "moulay_abderrahmane": "#f2a600",
    "yacoub_el_mansour": "#ee7fac",
}


def style(figure: go.Figure, y_title: str, height: int = 380, legend: bool = True) -> go.Figure:
    figure.update_layout(
        height=height, margin=dict(l=60, r=24, t=40 if legend else 16, b=44),
        font=dict(family='system-ui, "Segoe UI", sans-serif', size=13, color=INK),
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff", showlegend=legend, hovermode="x unified",
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, font=dict(color=MUTED)))
    figure.update_xaxes(showgrid=False, linecolor=AXIS, tickfont=dict(color=MUTED))
    figure.update_yaxes(title=dict(text=y_title, font=dict(color=MUTED)), gridcolor=GRID,
                        zeroline=False, tickfont=dict(color=MUTED))
    return figure


def add_threshold(figure: go.Figure, threshold: float) -> None:
    figure.add_hline(y=threshold, line=dict(color=MUTED, width=1, dash="dot"),
                     annotation=dict(text=f"Seuil sec {threshold:g}".replace("-", "−"),
                                     font=dict(size=11, color=MUTED)),
                     annotation_position="right")
    figure.update_layout(margin_r=96)


def spi_history(drought: pd.DataFrame, threshold: float) -> go.Figure:
    figure = go.Figure()
    for name, mask, color in (("Plus humide que la normale", drought.spi3.ge(0), WET),
                              ("Plus sec que la normale", drought.spi3.lt(0), DRY)):
        figure.add_bar(x=drought.month, y=drought.spi3.where(mask), name=name, marker=dict(color=color, line_width=0),
                       hovertemplate="%{y:.2f}")
    style(figure, "SPI-3 (sans unité)")
    figure.update_layout(barmode="overlay", bargap=0.15)
    figure.update_xaxes(hoverformat="%m/%Y")
    add_threshold(figure, threshold)
    return figure


def monthly_rain(drought: pd.DataFrame) -> go.Figure:
    figure = go.Figure(go.Bar(x=drought.month, y=drought.rain_mm, marker=dict(color=OBSERVED, line_width=0),
                              hovertemplate="%{y:.1f} mm<extra></extra>"))
    style(figure, "Pluie (mm/mois)", height=280, legend=False)
    figure.update_layout(margin_r=96)  # same time axis width as the SPI chart above
    figure.update_xaxes(hoverformat="%m/%Y")
    return figure


def backtest(forecast: pd.DataFrame, baselines: pd.DataFrame, threshold: float) -> go.Figure:
    persistence = baselines.loc[baselines.model_id.eq("persistence")]
    figure = go.Figure()
    figure.add_scatter(x=persistence.target_month, y=persistence.predicted_spi3, name="Persistance (référence simple)",
                       mode="lines", line=dict(color=BASELINE, width=2, dash="dot"), hovertemplate="%{y:.2f}")
    figure.add_scatter(x=forecast.target_month, y=forecast.observed_spi3, name="SPI-3 calculé a posteriori",
                       mode="lines+markers", line=dict(color=OBSERVED, width=2), marker=dict(size=8),
                       hovertemplate="%{y:.2f}")
    figure.add_scatter(x=forecast.target_month, y=forecast.spi3_pred, name="Prévision Ridge rétrospective",
                       mode="lines+markers", line=dict(color=PREDICTED, width=2),
                       marker=dict(size=8, symbol="diamond"), hovertemplate="%{y:.2f}")
    style(figure, "SPI-3 (sans unité)", height=430)
    figure.update_xaxes(hoverformat="%m/%Y", tickformat="%m/%Y")
    add_threshold(figure, threshold)
    return figure


def dam_history(dams: pd.DataFrame, dam_ids: list[str], column: str, y_title: str) -> go.Figure:
    names = dams.drop_duplicates("dam_id").set_index("dam_id").dam_name_source
    figure = go.Figure()
    for dam_id in dam_ids:
        series = dam_series(dams, dam_id, column)
        figure.add_scatter(x=series.index, y=series, name=names[dam_id], mode="lines", connectgaps=False,
                           line=dict(color=DAM_COLORS[dam_id], width=2), hovertemplate="%{y:.2f}")
    style(figure, y_title, height=430)
    for day in missing_dam_dates(dams):
        figure.add_vline(x=day, line=dict(color=MUTED, width=1, dash="dot"))
        figure.add_annotation(x=day, y=0, yref="paper", yanchor="bottom", xanchor="left", showarrow=False,
                              text=f" {day:%d/%m} : donnée absente", font=dict(size=11, color=MUTED))
    figure.update_xaxes(hoverformat="%d/%m/%Y", tickformat="%d/%m")
    return figure


def point_map(latitude: float, longitude: float, value: float, label: str) -> go.Figure:
    """Offline coordinate plot: one marker, no basemap, no interpolated surface."""
    figure = go.Figure(go.Scatter(
        x=[longitude], y=[latitude], mode="markers+text", text=["Point NASA POWER"], textposition="top center",
        marker=dict(size=18, color=DRY if value < 0 else WET, line=dict(color="#ffffff", width=2)),
        hovertemplate=(f"Point NASA POWER<br>{abs(latitude)}° N, {abs(longitude)}° O<br>"
                       f"SPI-3 {label} : {value:.2f}<extra></extra>")))
    style(figure, "Latitude (° N)", height=380, legend=False)
    figure.update_layout(hovermode="closest")
    figure.update_xaxes(range=[longitude - 1, longitude + 1], showgrid=True, gridcolor=GRID, dtick=0.5,
                        title=dict(text="Longitude (°, négatif = ouest)", font=dict(color=MUTED)))
    figure.update_yaxes(range=[latitude - 0.7, latitude + 0.7], dtick=0.5)
    return figure


def scenario_comparison(names: list[str], demand: tuple, reference: tuple, optimized: tuple) -> go.Figure:
    figure = go.Figure()
    for label, values, color in (("Demande hypothétique", demand, AXIS), ("Référence proportionnelle", reference, BASELINE),
                                 ("Répartition pondérée", optimized, PREDICTED)):
        figure.add_bar(x=names, y=values, name=label, marker=dict(color=color, line_width=0),
                       hovertemplate="%{y:,.0f} m³")
    style(figure, "Volume (m³)")
    figure.update_layout(barmode="group", separators=", ")
    return figure
