"""Streamlit screens; numbers come only from verified prepared tables."""

from dataclasses import replace

import pandas as pd
import streamlit as st

from aquamind.dashboard import api_client
from aquamind.dashboard import data as dashboard_data
from aquamind.dashboard import figures
from aquamind.dashboard.assistant_view import assistant_view
from aquamind.dashboard.satellite_view import satellite_view
from aquamind.dashboard.scenario_view import scenario_view
from aquamind.dashboard.zones_view import zones_view

PAGES = ["Vue d'ensemble", "Sécheresse", "Barrages", "Qualité, carte et export", "Scénarios d'allocation",
         "Mailles du bassin", "Assistant", "Satellite et cultures"]
BADGES = {
    "observation": ":blue-badge[OBSERVATION]",
    "index": ":violet-badge[INDICE CALCULÉ]",
    "prediction": ":orange-badge[PRÉVISION RÉTROSPECTIVE]",
}
CLASS_LABELS = {
    "extremely_dry": "Extrêmement sec", "severely_dry": "Très sec", "moderately_dry": "Modérément sec",
    "near_normal": "Proche de la normale", "moderately_wet": "Modérément humide",
    "very_wet": "Très humide", "extremely_wet": "Extrêmement humide",
}
MODEL_LABELS = {"ridge_alpha_1": "Ridge (retenu)", "persistence": "Persistance",
                "monthly_train_climatology": "Climatologie mensuelle"}
QUALITY_LABELS = {"ok": "Contrôles passés", "suspect": "À examiner", "missing": "Indisponible"}
PLOT = dict(width="stretch", theme=None, config={"displaylogo": False})


def number(value: float, digits: int = 2, signed: bool = False) -> str:
    """French decimal comma and real minus sign; null stays explicit."""
    if pd.isna(value):
        return "Indisponible"
    return f"{value:{'+' if signed else ''}.{digits}f}".replace("-", "−").replace(".", ",")


@st.cache_data(show_spinner="Contrôle des données préparées…", ttl=600)
def _load():
    return dashboard_data.load_dashboard_data()


@st.cache_data(show_spinner="Lecture de l'API locale…", ttl=60)
def _api_dams(url: str):
    return api_client.fetch_dams(url)


def overview(bundle, first: int, last: int) -> None:
    st.title("Vue d'ensemble")
    drought = dashboard_data.filter_years(bundle.drought, "month", first, last)
    climate = dashboard_data.filter_years(bundle.climate, "month", first, last)
    latest, weather = drought.iloc[-1], climate.iloc[-1]
    st.subheader(f"Climat au point Marrakech — {latest.month:%m/%Y}")
    label = CLASS_LABELS.get(latest.spi_class, "Indisponible")
    st.markdown(f"{BADGES['index']} **{label}.** Dernier mois de la période choisie. "
                "Estimations NASA sur grille, pas une station.")
    columns = st.columns(4)
    columns[0].metric("SPI-3 (sans unité)", number(latest.spi3, signed=True))
    columns[1].metric("Pluie du mois (mm)", number(latest.rain_mm, 1))
    columns[2].metric("Pluie sur trois mois (mm)", number(latest.rain_3m_mm, 1))
    columns[3].metric("Température moyenne (°C)", number(weather.temp_c, 1))
    if latest.quality_flag != "ok":
        st.warning(f"Qualité de ce mois : {QUALITY_LABELS[latest.quality_flag].lower()}. Valeur conservée telle quelle.")

    day = bundle.freshness["dams_last"]
    snapshot = dashboard_data.dam_snapshot(bundle.dams, day)
    st.subheader(f"Barrages du Tensift — {day:%d/%m/%Y}")
    st.markdown(f"{BADGES['observation']} Période propre aux barrages, sans lien de date avec la météo ci-dessus.")
    reserve, capacity = snapshot.reserve_Mm3.sum(min_count=5), snapshot.capacity_Mm3.sum(min_count=5)
    columns = st.columns(4)
    columns[0].metric("Barrages suivis", len(snapshot))
    columns[1].metric("Réserve totale (Mm³)", number(reserve, 1))
    columns[2].metric("Capacité totale (Mm³)", number(capacity, 1))
    columns[3].metric("Remplissage global (%)", number(100 * reserve / capacity, 1))

    ridge = bundle.metrics.set_index("model_id").loc["ridge_alpha_1"]
    st.subheader("Fiabilité de la prévision")
    st.markdown(f"{BADGES['prediction']} Test 2022–2024, {int(ridge.n)} mois. Le modèle ne constitue pas une alerte fiable.")
    columns = st.columns(4)
    columns[0].metric("Erreur moyenne Ridge (SPI)", number(ridge.mae, 3))
    persistence = bundle.metrics.set_index("model_id").loc["persistence"]
    columns[1].metric("Erreur moyenne persistance (SPI)", number(persistence.mae, 3))
    columns[2].metric("Mois secs détectés", f"{int(ridge.tp)} sur {int(ridge.drought_n)}")
    columns[3].metric("Dernier mois prévu", f"{bundle.freshness['forecast_last']:%m/%Y}")

    st.subheader("Sources et fraîcheur")
    st.dataframe(source_table(bundle), hide_index=True, width="stretch",
                 column_config={"Lien": st.column_config.LinkColumn("Lien", display_text="Ouvrir")})


def source_table(bundle) -> pd.DataFrame:
    fresh = bundle.freshness
    registry = bundle.sources.drop_duplicates("source_id").set_index("source_id")
    period = f"{bundle.drought.month.min():%d/%m/%Y} – {fresh['weather_last']:%d/%m/%Y}"
    # Short display labels; the full registry wording is kept in the CSV exports.
    licences = {"nasa_power_daily": "Non précisée ; citation NASA", "abh_tensift": "ODbL 1.0"}
    rows = [
        ("Pluie et température, 1 point", "Estimation sur grille", period, "NASA POWER", "nasa_power_daily"),
        ("Réserves, 5 barrages", "Observation", f"{fresh['dams_first']:%d/%m/%Y} – {fresh['dams_last']:%d/%m/%Y}",
         "ABH Tensift", "abh_tensift"),
        ("SPI-3 prévu, 1 point", "Prévision rétrospective",
         f"{bundle.forecast.target_month.min():%m/%Y} – {fresh['forecast_last']:%m/%Y}",
         "AquaMind, sur NASA POWER", "nasa_power_daily"),
    ]
    return pd.DataFrame([{"Donnée": name, "Statut": status, "Période": span, "Source": source,
                          "Licence": licences[key], "Lien": registry.loc[key, "url"]}
                         for name, status, span, source, key in rows])


def drought_view(bundle, first: int, last: int) -> None:
    st.title("Sécheresse météorologique")
    threshold = float(bundle.config["spi"]["drought_threshold"])
    drought = dashboard_data.filter_years(bundle.drought, "month", first, last)
    st.subheader(f"Indice SPI-3, {first}–{last}")
    st.markdown(f"{BADGES['index']} Écart de la pluie sur trois mois à la normale 1981–2010. "
                "Ce n'est ni un taux de remplissage, ni une mesure de pénurie.")
    st.plotly_chart(figures.spi_history(drought, threshold), key="spi_history", **PLOT)
    st.markdown("**Pluie mensuelle** · estimation NASA POWER")
    st.plotly_chart(figures.monthly_rain(drought), key="monthly_rain", **PLOT)
    finite = drought.spi3.notna().sum()
    st.caption(f"{int(drought.is_drought.sum())} mois secs sur {finite} mois calculés ; "
               f"{int(drought.spi3.isna().sum())} mois indisponibles.")
    with st.expander("Voir les valeurs mensuelles"):
        table = drought[["month", "rain_mm", "rain_3m_mm", "spi3", "spi_class", "quality_flag"]].copy()
        table["month"] = table.month.dt.strftime("%Y-%m")
        table["spi_class"] = table.spi_class.map(CLASS_LABELS)
        table["quality_flag"] = table.quality_flag.map(QUALITY_LABELS)
        table.columns = ["Mois", "Pluie (mm)", "Pluie 3 mois (mm)", "SPI-3", "Classe", "Qualité"]
        st.dataframe(table, hide_index=True, width="stretch")

    st.subheader("Prévision à un mois, test 2022–2024")
    st.markdown(f"{BADGES['prediction']} Rejeu historique, indépendant de la période choisie à gauche. "
                f"Dernière donnée source : {bundle.freshness['weather_last']:%d/%m/%Y}. Aucune prévision actuelle.")
    st.plotly_chart(figures.backtest(bundle.forecast, bundle.baselines, threshold), key="backtest", **PLOT)
    st.info("Intervalle d'incertitude : non estimable. Aucun intervalle ni probabilité n'a été validé.")

    st.markdown("**Comparaison sur les mêmes 36 mois**")
    st.dataframe(metrics_table(bundle.metrics), hide_index=True, width="stretch")
    ridge = bundle.metrics.set_index("model_id").loc["ridge_alpha_1"]
    st.warning(f"Le modèle manque {int(ridge.fn)} mois secs sur {int(ridge.drought_n)}. "
               "L'absence d'alerte ne signifie pas l'absence de sécheresse.")
    st.markdown("""
- **Zone :** un seul point de grille ; rien n'est démontré pour le reste du bassin.
- **Échantillon :** 96 mois d'entraînement et trois années de test.
- **Extrêmes :** ils sont atténués ; août 2023 et janvier 2024 sont mieux estimés par la persistance.
- **Dates :** la date de publication réelle des données NASA est inconnue ; la coupure en fin de mois est théorique.
""")
    with st.expander("Voir les prévisions mois par mois"):
        table = bundle.forecast[["nominal_issue_date", "target_month", "spi3_pred", "observed_spi3",
                                 "target_quality_flag"]].copy()
        table["nominal_issue_date"] = table.nominal_issue_date.dt.strftime("%Y-%m-%d")
        table["target_month"] = table.target_month.dt.strftime("%Y-%m")
        table["target_quality_flag"] = table.target_quality_flag.map(QUALITY_LABELS)
        table.columns = ["Coupure théorique", "Mois prévu", "SPI-3 prévu", "SPI-3 calculé a posteriori", "Qualité"]
        st.dataframe(table, hide_index=True, width="stretch")


def metrics_table(metrics: pd.DataFrame) -> pd.DataFrame:
    ordered = metrics.set_index("model_id").loc[list(MODEL_LABELS)].reset_index()
    return pd.DataFrame({
        "Méthode": ordered.model_id.map(MODEL_LABELS),
        "MAE": ordered.mae.map(lambda v: number(v, 3)), "RMSE": ordered.rmse.map(lambda v: number(v, 3)),
        "Biais": ordered.bias.map(lambda v: number(v, 3, signed=True)),
        "Mois secs détectés": [f"{int(t)} sur {int(n)}" for t, n in zip(ordered.tp, ordered.drought_n)],
        "Fausses alertes": ordered.fp.astype(int), "F1": ordered.f1.map(lambda v: number(v, 2)),
    })


def dams_view(bundle) -> None:
    st.title("Barrages du Tensift")
    fresh = bundle.freshness
    st.markdown(f"{BADGES['observation']} ABH Tensift, du {fresh['dams_first']:%d/%m/%Y} au "
                f"{fresh['dams_last']:%d/%m/%Y}. Aucune prévision : quatre mois ne suffisent pas.")
    names = bundle.dams.drop_duplicates("dam_id").set_index("dam_id").dam_name_source.sort_index()
    left, right = st.columns([3, 1])
    chosen = left.multiselect("Barrages", names.index.tolist(), default=names.index.tolist(),
                              format_func=names.get, key="dam_selection")
    measure = right.radio("Mesure", ["Remplissage (%)", "Réserve (Mm³)"], key="dam_measure")
    if not chosen:
        st.info("Sélectionnez au moins un barrage.")
        return
    column = "fill_pct" if measure == "Remplissage (%)" else "reserve_Mm3"
    st.plotly_chart(figures.dam_history(bundle.dams, chosen, column, measure), key="dam_history", **PLOT)
    absent = dashboard_data.missing_dam_dates(bundle.dams)
    st.caption("Jours absents de la source, laissés vides : " + ", ".join(f"{d:%d/%m/%Y}" for d in absent)
               + ". L'axe vertical ne commence pas à zéro.")

    st.subheader("Relevé d'un jour")
    day = pd.Timestamp(st.date_input("Date", value=fresh["dams_last"].date(), min_value=fresh["dams_first"].date(),
                                     max_value=fresh["dams_last"].date(), format="DD/MM/YYYY", key="dam_day"))
    snapshot = dashboard_data.dam_snapshot(bundle.dams.loc[bundle.dams.dam_id.isin(chosen)], day)
    if snapshot.empty:
        st.warning(f"Aucun relevé publié pour le {day:%d/%m/%Y}. La valeur n'est pas estimée.")
    else:
        snapshot["quality_flag"] = snapshot.quality_flag.map(QUALITY_LABELS)
        snapshot.columns = ["Barrage (libellé source)", "Capacité (Mm³)", "Réserve (Mm³)", "Remplissage (%)",
                            "Qualité", "Fichier source"]
        st.dataframe(snapshot, hide_index=True, width="stretch")
    st.caption("1 Mm³ = un million de m³. Coordonnées des barrages non vérifiées : pas de carte.")


def quality_view(bundle, first: int, last: int) -> None:
    st.title("Qualité, carte et export")
    drought = dashboard_data.filter_years(bundle.drought, "month", first, last)
    st.subheader(f"Qualité du SPI-3, {first}–{last}")
    columns = st.columns(4)
    for column, flag in zip(columns, QUALITY_LABELS):
        column.metric(f"{QUALITY_LABELS[flag]} (mois)", int(drought.quality_flag.eq(flag).sum()))
    columns[3].metric("Confirmation requise (mois)", int(drought.independent_confirmation_required.sum()))
    st.caption("« À examiner » signale une réserve de calibration ou une valeur inhabituelle. "
               "Les valeurs sont conservées. « Contrôles passés » ne vaut pas confirmation indépendante.")

    pilot = bundle.config["pilot"]
    latest = drought.iloc[-1]
    st.subheader("Point météo couvert")
    st.markdown(f"{BADGES['index']} SPI-3 de {latest.month:%m/%Y} : **{number(latest.spi3, signed=True)}** "
                f"({CLASS_LABELS.get(latest.spi_class, 'Indisponible').lower()}).")
    if pd.notna(latest.spi3):
        st.plotly_chart(figures.point_map(pilot["latitude"], pilot["longitude"], latest.spi3,
                                          f"{latest.month:%m/%Y}"), key="point_map", **PLOT)
    st.caption("Bleu : SPI positif ; rouge : SPI négatif. Résolution native de la météo : ½° de latitude × ⅝° de "
               "longitude (documentation NASA POWER). Un seul point : aucune carte de risque du bassin n'en est déduite. "
               "Repère de coordonnées sans fond de carte, utilisable hors ligne.")

    st.subheader("Exports CSV")
    st.markdown("Chaque ligne porte son statut, ses unités, sa source et sa licence. L'export SPI-3 suit la période "
                "choisie ; les deux autres sont complets.")
    exports = [
        ("SPI-3 calculé", f"aquamind_spi3_{first}_{last}.csv", dashboard_data.export_drought(drought, bundle.sources)),
        ("Prévisions rétrospectives", "aquamind_forecast_retrospective_2022_2024.csv",
         dashboard_data.export_forecast(bundle.forecast, bundle.sources)),
        ("Observations des barrages", "aquamind_dams_2026.csv", dashboard_data.export_dams(bundle.dams, bundle.sources)),
    ]
    for column, (label, name, frame) in zip(st.columns(3), exports):
        column.download_button(f"{label} ({len(frame)} lignes)", dashboard_data.to_csv_bytes(frame), name,
                               "text/csv", key=name.split("_")[1], width="stretch")
    st.caption("Barrages : ABH Tensift, licence ODbL. Météo : NASA Langley Research Center POWER Project.")


def main() -> None:
    st.set_page_config(page_title="AquaMind AI", layout="wide")
    with st.sidebar:
        st.markdown("## AquaMind AI")
        st.caption("Aide à la décision sur l'eau, bassin du Tensift. Prototype de recherche.")
        page = st.radio("Écran", PAGES, key="page")
    if page == PAGES[4]:  # hypothetical inputs only: no prepared table is read
        scenario_view()
        return
    if page == PAGES[5]:  # V1: its own versioned files, independent of the MVP tables
        zones_view()
        return
    if page == PAGES[6]:
        assistant_view()
        return
    if page == PAGES[7]:
        satellite_view()
        return
    try:
        bundle = _load()
    except dashboard_data.DataUnavailable as error:
        st.title("Données indisponibles")
        st.error(str(error))
        st.markdown("Aucune valeur de remplacement n'est affichée. Voir README.md pour préparer les données.")
        return
    with st.sidebar:
        st.selectbox("Zone météo", ["Marrakech (31,6° N, 8,0° O)"], key="zone",
                     help="Seule zone disponible : un point de grille NASA.")
        years = bundle.drought.month.dt.year
        first, last = st.slider("Période météo", int(years.min()), int(years.max()),
                                (int(years.min()), int(years.max())), key="years",
                                help="S'applique au climat et au SPI-3, pas aux barrages ni au test du modèle.")
        st.divider()
        st.caption(f"Météo jusqu'au {bundle.freshness['weather_last']:%d/%m/%Y}  \n"
                   f"Barrages jusqu'au {bundle.freshness['dams_last']:%d/%m/%Y}  \n"
                   "Données locales, sans mise à jour en direct.")
    if page == PAGES[0]:
        overview(bundle, first, last)
    elif page == PAGES[1]:
        drought_view(bundle, first, last)
    elif page == PAGES[2]:
        try:
            url = api_client.api_url()
            if url:
                bundle = replace(bundle, dams=_api_dams(url))
        except dashboard_data.DataUnavailable as error:
            st.error(str(error))
            return
        if url:
            st.caption(f"Source des observations : API locale {url}")
        dams_view(bundle)
    else:
        quality_view(bundle, first, last)
