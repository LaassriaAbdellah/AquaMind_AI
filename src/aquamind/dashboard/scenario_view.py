"""Allocation scenario screen. Every input is hypothetical; all results come from the tested solver."""

from datetime import date

import pandas as pd
import streamlit as st

from aquamind.dashboard import figures
from aquamind.dashboard.data import to_csv_bytes
from aquamind.scenarios.export import scenario_id, to_frame, to_json_bytes
from aquamind.scenarios.inputs import MAX_VOLUME_M3, MAX_WEIGHT, Scenario, ScenarioError, Sector
from aquamind.scenarios.solver import ScenarioResult, solve

# Example values only: (label, demand, minimum, weight). Same as configs/demo_scenario.json.
SECTORS = {
    "drinking_water": ("Eau potable", 40_000.0, 30_000.0, 5.0),
    "agriculture": ("Agriculture", 70_000.0, 20_000.0, 2.0),
    "industry": ("Industrie", 15_000.0, 5_000.0, 3.0),
}
SUPPLY_M3, PERIOD = 100_000.0, (date(2027, 7, 1), date(2027, 7, 31))


def volume(value: float) -> str:
    return f"{value:,.0f}".replace(",", "\u202f")


def read_form() -> Scenario:
    start_col, end_col, supply_col = st.columns(3)
    start = start_col.date_input("Début de période", PERIOD[0], format="DD/MM/YYYY", key="scn_start")
    end = end_col.date_input("Fin de période", PERIOD[1], format="DD/MM/YYYY", key="scn_end")
    supply = supply_col.number_input("Offre disponible (m³)", 0.0, MAX_VOLUME_M3, SUPPLY_M3, 1_000.0,
                                     format="%.0f", key="scn_supply")
    sectors = []
    for sector_id, (label, demand, minimum, weight) in SECTORS.items():
        st.markdown(f"**{label}**")
        a, b, c = st.columns(3)
        sectors.append(Sector(
            sector_id,
            a.number_input("Demande (m³)", 0.0, MAX_VOLUME_M3, demand, 1_000.0, format="%.0f",
                           key=f"scn_demand_{sector_id}"),
            b.number_input("Minimum à garantir (m³)", 0.0, MAX_VOLUME_M3, minimum, 1_000.0, format="%.0f",
                           key=f"scn_minimum_{sector_id}"),
            c.number_input("Poids du déficit", 0.0, MAX_WEIGHT, weight, 1.0, format="%.2f",
                           key=f"scn_weight_{sector_id}")))
    return Scenario(start, end, supply, tuple(sectors))


def comparison_table(result: ScenarioResult) -> pd.DataFrame:
    rows = []
    for index, sector in enumerate(result.scenario.sectors):
        rows.append({"Secteur": SECTORS[sector.sector_id][0],
                     "Référence (m³)": volume(result.reference.allocation_m3[index]),
                     "Pondérée (m³)": volume(result.optimized.allocation_m3[index]),
                     "Déficit réf. (m³)": volume(result.reference.deficit_m3[index]),
                     "Déficit pond. (m³)": volume(result.optimized.deficit_m3[index])})
    return pd.DataFrame(rows)


def scenario_view() -> None:
    st.title("Scénarios d'allocation")
    st.error("**SCÉNARIO FICTIF.** Offre, demandes, minima et poids sont des hypothèses saisies. "
             "Aucune donnée observée n'est utilisée et aucun ouvrage n'est piloté.")
    st.markdown("Les poids traduisent un choix de priorité, pas une règle officielle. "
                "Tous les volumes portent sur la même période.")
    try:
        result = solve(read_form())
    except ScenarioError as error:
        st.warning(f"Saisie à corriger : {error}")
        return

    st.subheader("Résultat")
    if result.status == "infeasible":
        st.error(f"Scénario infaisable : {result.reason}. Aucune répartition n'est proposée.")
    else:
        reference, optimized = result.reference, result.optimized
        columns = st.columns(4)
        columns[0].metric("Déficit total (m³)", volume(optimized.total_deficit_m3))
        columns[1].metric("Pondéré, référence", volume(reference.weighted_deficit))
        columns[2].metric("Pondéré, optimisé", volume(optimized.weighted_deficit))
        columns[3].metric("Non utilisé (m³)", volume(optimized.unused_supply_m3))
        st.caption("Déficit pondéré : somme des poids × déficits, sans unité physique propre.")
        st.dataframe(comparison_table(result), hide_index=True, width="stretch")
        st.plotly_chart(figures.scenario_comparison(
            [SECTORS[s.sector_id][0] for s in result.scenario.sectors],
            tuple(s.demand_m3 for s in result.scenario.sectors), reference.allocation_m3,
            optimized.allocation_m3), key="scenario_chart", width="stretch", theme=None,
            config={"displaylogo": False})
        st.caption("Référence : les minima, puis le reste au prorata des demandes restantes. Pondérée : déficit "
                   "pondéré minimal ; à poids égaux, partage au prorata. Pertes et réseau non modélisés.")

    name = scenario_id(result)
    left, right = st.columns(2)
    left.download_button("Exporter en CSV", to_csv_bytes(to_frame(result)), f"aquamind_{name}.csv", "text/csv",
                         key="scn_csv", width="stretch")
    right.download_button("Exporter en JSON", to_json_bytes(result), f"aquamind_{name}.json", "application/json",
                          key="scn_json", width="stretch")
