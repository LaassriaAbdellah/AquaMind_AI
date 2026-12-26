"""V08-04: two dates side by side, quality shown, and a hypothetical crop need form."""

from datetime import date
import json

import pandas as pd
import streamlit as st

from aquamind.config import PROJECT_ROOT
from aquamind.scenarios.crop import crop_water_need

RESULTS = PROJECT_ROOT / "docs" / "v08_02_results.json"
PICTURES = PROJECT_ROOT / "data" / "processed" / "imagery"
LAYERS = {"colour": "Fausses couleurs (végétation en rouge)", "ndvi": "NDVI (vert : végétation)",
          "water": "Eau selon NDWI (bleu)"}


def fr(value, digits=2):
    return "Indisponible" if value is None else f"{value:.{digits}f}".replace(".", ",")


def images_part() -> None:
    results = json.loads(RESULTS.read_text(encoding="utf-8"))
    st.markdown(":green-badge[ESTIMATION SATELLITE] Sentinel-2 L2A, 10 m, secteur du barrage "
                "Lalla Takerkoust")
    layer = st.radio("Couche", list(LAYERS), format_func=LAYERS.get, horizontal=True, key="layer")
    for column, scene in zip(st.columns(2), results["scenes"]):
        with column:
            st.subheader(f"{date.fromisoformat(scene['date']):%d/%m/%Y}")
            picture = PICTURES / scene["scene"] / f"{layer}.png"
            if picture.is_file():
                st.image(str(picture), width="stretch")
            else:
                st.warning("Image absente : voir docs/v08_checks.md.")
            st.caption(f"Pixels valides : {fr(100 * scene['valid_share'], 1)} % "
                       f"(seuil {100 * results['min_valid_share']:.0f} %).")
            if not scene["usable"]:
                st.error("Couverture insuffisante : aucune valeur n'est calculée.")
            st.metric("Plus grand plan d'eau, NDWI (km²)", fr(scene["largest_water_body_km2_ndwi"]))
            st.metric("Même surface selon MNDWI (km²)", fr(scene["largest_water_body_km2_mndwi"]))
            st.metric("Part végétalisée (NDVI > 0,4)",
                      fr(100 * scene["vegetated_share_ndvi_over_0_4"], 1) + " %"
                      if scene["usable"] else "Indisponible")
    st.warning("L'écart entre NDWI et MNDWI montre que la surface dépend de la méthode. Aucune "
               "conversion en volume, aucune cause attribuée, pas de comparaison avec une carte "
               "de référence. Seuils non calibrés.")
    st.caption("Contient des données Copernicus Sentinel modifiées 2026 ; extraits obtenus via "
               "Earth Search (AWS Open Data). Magenta : pixel masqué.")
    st.download_button("Exporter les indicateurs (CSV)",
                       pd.DataFrame(results["scenes"]).assign(kind=results["kind"])
                       .to_csv(index=False).encode("utf-8"),
                       "aquamind_satellite_2026.csv", "text/csv", key="satellite_export")


def crop_part() -> None:
    st.subheader("Besoin en eau d'une culture (FAO-56)")
    st.markdown(":red-badge[HYPOTHÈSES SAISIES] Aucune valeur n'est mesurée ni déduite des images.")
    with st.form("crop"):
        columns = st.columns(2)
        start = columns[0].date_input("Début", date(2026, 8, 1), key="crop_start")
        end = columns[1].date_input("Fin", date(2026, 8, 31), key="crop_end")
        fields = {"et0_mm": columns[0].number_input("ET0 sur la période (mm)", value=None),
                  "kc": columns[1].number_input("Coefficient cultural Kc", value=None),
                  "effective_rain_mm": columns[0].number_input("Pluie efficace (mm)", value=None),
                  "area_ha": columns[1].number_input("Surface (ha)", value=None),
                  "efficiency": columns[0].number_input("Efficacité d'irrigation (0 à 1)",
                                                        value=None)}
        submitted = st.form_submit_button("Calculer")
    if not submitted:
        return
    if any(value is None for value in fields.values()):
        st.info("Informations manquantes : renseigner les cinq valeurs. Aucune n'est supposée.")
        return
    try:
        result = crop_water_need(period_start=start, period_end=end, **fields)
    except ValueError as error:
        st.error(str(error))
        return
    columns = st.columns(3)
    columns[0].metric("ETc (mm)", fr(result["etc_mm"], 1))
    columns[1].metric("Besoin net (mm)", fr(result["net_need_mm"], 1))
    columns[2].metric("Volume brut (m³)", fr(result["gross_volume_m3"], 0))
    st.caption("Estimation arithmétique à partir de vos hypothèses, pas une consigne d'irrigation.")
    st.download_button("Exporter le calcul (JSON)", json.dumps(result, indent=2), "crop_need.json",
                       "application/json", key="crop_export")


def satellite_view() -> None:
    st.title("Satellite et cultures")
    if RESULTS.is_file():
        images_part()
    else:
        st.warning("Aucun résultat satellite enregistré.")
    st.divider()
    crop_part()
