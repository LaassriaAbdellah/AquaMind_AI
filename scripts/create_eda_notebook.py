"""Create the clean presentation notebook; refuse to replace an edited one."""

from pathlib import Path
import nbformat as nbf


ROOT = Path(__file__).resolve().parents[1]
destination = ROOT / "notebooks/01_data_quality_and_eda.ipynb"
if destination.exists():
    raise SystemExit("Notebook already exists; edit it directly instead of overwriting")

markdown, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
    markdown("""# AquaMind AI — Comprendre les données avant de modéliser
**M01 · Data Engineering & EDA — présentation PFE**

**Question :** quelles variations et quelles limites les données permettent-elles de décrire ?

NASA POWER : une maille représentative de Marrakech, 1981–2024, jours LST. ABH Tensift : cinq barrages, août–novembre 2026, attribution ABH / ODbL. Les deux périodes ne se recouvrent pas : aucune corrélation pluie–réserves n'est calculée.

Le notebook présente les sorties de fonctions réutilisables, sans logique de transformation cachée. Aucun SPI ni modèle n'est calculé à cette étape. Les chiffres affichés sont ceux de l'exécution réelle."""),
    code("""from aquamind.data.eda import run_eda
from IPython.display import display, Markdown

analysis = run_eda()
summary = analysis['summary']
display(Markdown(f\"**{summary['daily_rows']:,} jours → {summary['monthly_rows']} mois, dont {summary['complete_months']} complets.**\"))"""),
    markdown("""## 1. Qualité et disponibilité
Les contrôles M01-01..03 ont validé l'identité des fichiers et les clés, unités et taux. L'EDA contrôle les empreintes des tables préparées avant de les lire. Les cellules ci-dessous ne relancent pas le téléchargement ni la normalisation.

La pluie et la température moyenne couvrent 1981–2024 ; les cinq variables supplémentaires ne sont fournies qu'à partir de 2000. Une absence n'est jamais remplacée par zéro. Le 8 novembre 2026 reste absent des réserves."""),
    code("analysis['figures']['data_coverage'].show(renderer='plotly_mimetype')"),
    markdown("""## 2. Statistiques descriptives
Les statistiques sont quotidiennes ; les effectifs des variables supplémentaires sont plus courts. Un maximum de pluie journalier n'est pas un cumul mensuel. Les quantiles n'ont pas de rôle de transformation ML ici."""),
    code("display(analysis['description'].round(2))"),
    markdown("""## 3. Variabilité annuelle et tendances descriptives
Totaux annuels calculés seulement sur douze mois complets ; températures annuelles pondérées par les jours valides. Les droites sur 1981–2024 résument l'évolution linéaire de cette série : aucune significativité, causalité ni extrapolation n'est revendiquée. L'analyse globale ne sert pas à régler un modèle sur le test 2022–2024."""),
    code("analysis['figures']['annual_weather'].show(renderer='plotly_mimetype')"),
    code("""display(Markdown(
    f\"Pluie annuelle moyenne : **{summary['mean_annual_rain_mm']:.1f} mm/an**. \\n\"
    f\"Minimum : {summary['min_annual_rain_mm']:.2f} mm en {summary['min_rain_year']}; maximum : {summary['max_annual_rain_mm']:.2f} mm en {summary['max_rain_year']}. \\n\"
    f\"Pentes descriptives : température **{summary['descriptive_temp_slope_c_per_decade']:+.3f} °C/décennie**, pluie **{summary['descriptive_rain_slope_mm_per_decade']:+.2f} mm/décennie**.\"))"""),
    markdown("""## 4. Saisonnalité : référence 1981–2010 uniquement
Douze moyennes mensuelles calculées sur la période de référence du futur SPI. Il s'agit de pluie et température, pas d'un indice de sécheresse. Le graphique utilise deux axes avec unités explicites."""),
    code("analysis['figures']['reference_seasonality'].show(renderer='plotly_mimetype')"),
    code("""display(analysis['seasonal'].round(2))
display(Markdown(f\"Octobre–avril concentre **{100 * summary['reference_oct_apr_rain_share']:.1f} %** de la pluie annuelle moyenne de référence. Les jours à pluie exactement nulle représentent **{100 * summary['dry_day_fraction']:.1f} %** de la série quotidienne complète.\"))"""),
    markdown("""## 5. Réserves observées — août à novembre 2026
Les courbes montrent les valeurs fournies et une rupture au jour absent. La comparaison des extrémités n'identifie pas les causes : apports, lâchers et prélèvements ne sont pas disponibles. Quatre mois ne suffisent pas pour une prévision robuste des volumes."""),
    code("analysis['figures']['dam_reserves'].show(renderer='plotly_mimetype')"),
    code("display(analysis['dam_stats'].round(3))"),
    markdown("""## 6. Entrée mensuelle prête pour M02
`aggregate_monthly` produit la somme des pluies et la moyenne des températures par mois calendaire. Chaque variable doit couvrir tous les jours attendus ; un jour absent, nul ou invalide empêche son agrégation complète. Les colonnes de couverture restent exportées et les frontières de mois sont vérifiées. Les valeurs nulles ne deviennent jamais une pluie nulle.

Sortie : `data/processed/climate_monthly.csv`, mois au format ISO (premier jour). Aucun cumul SPI-3 ni ajustement gamma avant validation et démarrage de M02."""),
    code("""display(analysis['monthly'].head(6))
display(analysis['monthly'][['rain_coverage', 'temp_coverage']].describe())"""),
    markdown("""## Bilan et limites pour l'entretien
- Une base météo quotidienne et mensuelle traçable, une seule maille ; aucune couverture nationale prétendue.
- Variabilité interannuelle et saisonnalité marquées ; une pente descriptive ne prouve pas une évolution statistiquement significative ou causale.
- Réserves décrites sur leur propre période ; aucune attribution automatique à la sécheresse.
- Quatre figures complémentaires ; pas de corrélation entre périodes incompatibles, de score de modèle ni de données simulées présentées comme réelles.

**Reproductibilité :** le module `aquamind.data.eda` exporte statistiques, QA JSON et HTML interactifs autonomes hors réseau sous `artifacts/reports/eda/`. Sources et licences : `docs/data_sources.md` et registre local. Le notebook source est versionné sans sorties ; la copie exécutée reste locale pour la présentation. Prochaine phase uniquement après validation explicite."""),
]
notebook = nbf.v4.new_notebook(cells=cells)
notebook.metadata.update(kernelspec={"display_name": "Python (AquaMind .venv)", "language": "python", "name": "python3"})
destination.parent.mkdir(parents=True, exist_ok=True)
nbf.write(notebook, destination)
print(destination.relative_to(ROOT))
