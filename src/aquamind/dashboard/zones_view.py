"""V07-04: SPI-3 on the acquired grid cells; one flat value per cell, no interpolation."""

import hashlib
import json

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from aquamind.config import PROJECT_ROOT
from aquamind.dashboard import figures

ZONES = PROJECT_ROOT / "configs" / "grid_zones.geojson"
RESULTS = PROJECT_ROOT / "docs" / "v07_03_results.json"
DROUGHT = PROJECT_ROOT / "data" / "processed" / "drought_grid_monthly.csv"
LIMIT = 2.5  # colour scale bound; values beyond it keep the end colour
METHODS = {"persistence": "Persistance", "monthly_train_climatology": "Climatologie mensuelle",
           "local_train": "Ridge appris sur la maille",
           "leave_one_cell_out": "Ridge appris sur les 8 autres",
           "mvp_cell_model": "Ridge de la maille de Marrakech"}


def load():
    """Cells, recorded results and the monthly index, or a readable reason."""
    zones = json.loads(ZONES.read_text(encoding="utf-8"))["features"]
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    if not DROUGHT.is_file():
        return zones, results, None, "Table par maille absente : voir docs/v07_03_checks.md."
    if hashlib.sha256(DROUGHT.read_bytes()).hexdigest() != results["drought_grid_sha256"]:
        return zones, results, None, "La table par maille diffère de la version enregistrée."
    return zones, results, pd.read_csv(DROUGHT), None


def month_table(zones, drought, month):
    """One row per cell, in the order of the zone file."""
    values = drought[drought["month"] == month].set_index("grid_id")
    rows = []
    for zone in zones:
        p = zone["properties"]
        rows.append({"grid_id": p["grid_id"], "month": month, "centre_lat": p["centre_lat"],
                     "centre_lon": p["centre_lon"], "basin_share": p["basin_share"],
                     "spi3": values["spi3"].get(p["grid_id"])})
    return pd.DataFrame(rows)


def colour(value):
    if pd.isna(value):
        return "#d9d9d9"
    strength = min(abs(value) / LIMIT, 1)
    end = (220, 60, 61) if value < 0 else (37, 125, 224)
    return "rgb({},{},{})".format(*(round(255 + (c - 255) * strength) for c in end))


def cell_map(zones, table):
    figure = go.Figure()
    for zone, row in zip(zones, table.itertuples()):
        ring = zone["geometry"]["coordinates"][0]
        text = "indisponible" if pd.isna(row.spi3) else f"{row.spi3:+.2f}"
        figure.add_scatter(x=[p[0] for p in ring], y=[p[1] for p in ring], mode="lines",
                           fill="toself", fillcolor=colour(row.spi3),
                           line=dict(color="#ffffff", width=2), hoveron="fills",
                           name=row.grid_id, text=f"{row.grid_id}<br>SPI-3 {text}",
                           hoverinfo="text")
        figure.add_annotation(x=row.centre_lon, y=row.centre_lat, showarrow=False,
                              text=text.replace("-", "−").replace(".", ","))
    figures.style(figure, "Latitude (° N)", height=480, legend=False)
    figure.update_layout(hovermode="closest")
    figure.update_xaxes(title=dict(text="Longitude (°, négatif = ouest)"))
    figure.update_yaxes(scaleanchor="x", scaleratio=1.17)
    return figure


def zones_view() -> None:
    st.title("Mailles du bassin")
    zones, results, drought, problem = load()
    st.caption(f"{len(zones)} mailles météo de ½° × ⅝° (environ 3 300 km² chacune). Une valeur par maille, "
               "sans interpolation. Ce ne sont ni des stations ni le contour exact du bassin.")
    if problem:
        st.warning(problem)
    else:
        months = sorted(drought.loc[drought["spi3"].notna(), "month"].unique(), reverse=True)
        month = st.selectbox("Mois", months, format_func=lambda m: f"{m[5:7]}/{m[:4]}", key="cell_month")
        table = month_table(zones, drought, month)
        st.markdown(":violet-badge[INDICE CALCULÉ] SPI-3 par maille, calibré sur 1981–2010")
        st.plotly_chart(cell_map(zones, table), key="cell_map", width="stretch", theme=None,
                        config={"displaylogo": False})
        st.caption(f"Rouge : plus sec que la normale ; bleu : plus humide ; saturation à ±{LIMIT}. "
                   "Gris : indisponible.")
        dry_only = st.checkbox("Seulement les mailles sèches (SPI-3 ≤ −1)", key="dry_only")
        shown = table[table["spi3"] <= -1] if dry_only else table
        st.dataframe(shown, hide_index=True, width="stretch")
        export = shown.assign(status="computed_index", source="NASA POWER",
                              zones="HydroBASINS v1c level 7")
        st.download_button(f"Exporter ({len(export)} lignes)", export.to_csv(index=False).encode("utf-8"),
                           f"aquamind_cells_{month[:7]}.csv", "text/csv", key="cells_export")
    st.subheader("Prévision à un mois, test rétrospectif 2022–2024")
    scores = pd.DataFrame([{"Méthode": METHODS[m], "Erreur moyenne (MAE)": round(v["mae_mean"], 3),
                            "Mois-mailles secs détectés": f"{v['drought_detected']} / {v['drought_months']}"}
                           for m, v in results["summary"].items()])
    st.dataframe(scores, hide_index=True, width="stretch")
    st.warning("La persistance détecte davantage de mois secs que Ridge. Aucune méthode ne convient pour "
               "une alerte. Test non indépendant : période déjà vue et mailles voisines liées.")
