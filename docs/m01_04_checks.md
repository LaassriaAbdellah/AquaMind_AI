# M01-04 — EDA, agrégation mensuelle et clôture M01

**18/12/2026 — VALIDE techniquement. Jalon M01 : GO technique, validation utilisateur attendue.** M01-01..03 ont été validées explicitement par l'utilisateur ; M01-04 et la clôture sont soumises à approbation. Aucun commit/push M01 effectué par l'agent ; M02 non commencée.

## Livrables consultables

- Notebook source : `notebooks/01_data_quality_and_eda.ipynb` (sans sorties embarquées).
- Notebook réellement exécuté : `artifacts/reports/eda/01_data_quality_and_eda.executed.ipynb` (**10 cellules de code**, quatre figures interactives et tableaux).
- Rapport HTML hors réseau : `artifacts/reports/eda/index.html`, quatre pages de figures, JavaScript Plotly partagé localement.
- Statistiques CSV : `daily_descriptive_statistics.csv`, `annual_weather.csv`, `reference_seasonality.csv`, `dam_changes.csv`, sous `artifacts/reports/eda/`.
- QA/rapport machine : `artifacts/reports/eda/data_quality.json` et `summary.json`.
- Entrée mensuelle M02 : `data/processed/climate_monthly.csv`, **528 mois complets**, janvier 1981–décembre 2024.

Les sorties exécutées/exports restent locaux et ignorés par Git ; le notebook source, les transformations et les preuves sont versionnables. Les droits/attributions des données sont conservés dans les notices et `docs/data_sources.md`. Pas de capture ni d'inspection visuelle manuelle revendiquée ; la présence des sorties Plotly et l'exécution effective du notebook sont vérifiées ci-dessous.

## Résultats réels et conclusions

| Analyse | Résultat / interprétation limitée |
|---|---|
| Base météo | 16 071 jours, une maille Marrakech ; 528 mois, 44 années complètes |
| Pluie annuelle moyenne | **279,91 mm/an** sur 1981–2024 |
| Variabilité de pluie | **134,99 mm en 1998** à **511,85 mm en 1996** ; forte variation d'une année à l'autre |
| Température quotidienne moyenne | **18,734 °C** sur l'historique complet |
| Pente température annuelle | **+0,3066 °C/décennie**, régression descriptive linéaire sur 1981–2024 |
| Pente pluie annuelle | **+5,9702 mm/décennie**, descriptive ; ne pas prétendre à une diminution démontrée sur cette série |
| Saisonnalité de référence | Sur 1981–2010, **88,44 %** des pluies moyennes d'octobre à avril ; janvier le plus arrosé, juillet le moins arrosé |
| Effectifs de référence | 30 mois par mois calendaire pour pluie/température, pas d'ajustement SPI effectué |
| Pluie journalière | **59,86 %** des jours à pluie exactement nulle ; 95e percentile des seuls jours à pluie >0 : **9,82 mm/j** |
| Réserves totales | **172,358 → 164,921 Mm³**, soit **−7,437 Mm³** entre les observations du 01/08 et du 30/11/2026 |
| Absence barrages | Le 08/11/2026 manque pour chacun des cinq barrages ; les courbes gardent une rupture |

Les cinq différences de réserve sont négatives : Abou El Abess Sebti −0,458 ; Lalla Takerkoust −2,238 ; Mohamed Ben Slimane El Jazouli −0,632 ; Moulay Abderrahmane −1,869 ; Yacoub El Mansour −2,240 Mm³. Ce sont des différences entre deux observations ; apports, prélèvements et lâchers n'étant pas connus, aucune attribution causale ni recommandation de gestion n'en découle.

Les droites annuelles sont descriptives, sans test de significativité, correction d'autocorrélation, attribution climatique ou extrapolation. Les séries météo (fin 2024) et barrages (2026) ne sont pas contemporaines et ne sont pas fusionnées. L'EDA de la période complète ne sert pas au réglage des modèles sur le futur test 2022–2024. Le futur SPI sera calibré exclusivement sur 1981–2010 en M02.

## Qualité et règles d'agrégation

Les empreintes des deux tables intermédiaires ont été comparées aux rapports de normalisation M01-02/03 avant analyse ; elles concordent. Les preuves précédentes (absence de doublons, unités, cohérence des taux, provenance) sont reprises dans `data_quality.json` sans relancer ingestion ou normalisation.

Pluie mensuelle = somme des profondeurs journalières valides ; température = moyenne quotidienne du mois. La couverture doit être de 100 % pour chaque variable. Jours absents, manquants, pluie négative ou conflit de source laissent la pluie mensuelle manquante (`NaN`, jamais remplacée par zéro). Un mois entier absent et les mois frontières partiels sont explicites. Une température absente ne supprime pas une pluie complète : compteurs/flags séparés. Années descriptives complètes seulement ; température annuelle pondérée par le nombre de jours.

Les 528 mois réels ont une couverture pluie/température de 100 %. Les cinq variables supplémentaires non fournies avant 2000 restent absentes dans la matrice de disponibilité ; elles n'invalident pas les mois de pluie. Aucun calcul SPI-3, cumul sur trois mois ni ajustement gamma anticipé. Le fichier mensuel est une entrée future, pas un effectif supervisé ML.

## Commandes et vérifications réellement exécutées

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.data.eda
.\.venv\Scripts\python.exe -X utf8 scripts/create_eda_notebook.py
.\.venv\Scripts\python.exe -X utf8 scripts/run_eda_notebook.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_eda.py tests/test_contracts.py::test_configuration_and_paths_do_not_depend_on_cwd tests/test_contracts.py::test_configuration_rejects_overlap_and_unsafe_output_paths
.\.venv\Scripts\python.exe -m pip check
```

- Derniers tests : **9 passed in 1.64s**, sept tests d'agrégation et deux contrôles de configuration après ajout du chemin mensuel.
- Agrégation : somme/moyenne/année bissextile, source non modifiée, jour absent, mois entier absent, valeur nulle/suspecte, frontière de mois et indépendance pluie/température. Fixtures fictives isolées.
- Notebook : **10 cellules exécutées avec succès dans le vrai noyau du venv**, puis copie exécutée enregistrée. Le source reste sans sorties. Quatre sorties Plotly MIME interactives et tableaux présents. Aucun serveur Jupyter complet ajouté.
- Validation finale nbformat des deux notebooks : PASS ; source sans sorties, quatre sorties MIME Plotly exécutées, aucune sortie d'erreur de cellule.
- `pip check` : **No broken requirements found** après installation facultative de nbformat 5.11.1, nbclient 0.11.0 et ipykernel 7.4.0. 25 distributions supplémentaires figées séparément dans requirements-notebook.lock ; runtime requirements.lock inchangé.
- Export mensuel relu et comparé à la table calculée ; QA/HTML/CSV produits lors de l'exécution du notebook. Dernier summary UTC `2026-12-18T15:18:06.327949+00:00` ; SHA-256 mensuel `5c475aabcc56c072c9fb2cb1595524cd7f8760ab98233dac7cbe1f1e25d7af4f`.
- Incident mineur corrigé : colonne quality_notes entièrement vide lue comme float par pandas, conversion explicite en chaîne avant fillna. Le notebook final s'exécute sans ce warning. Les messages du noyau local sur TCP/arrêt du parent n'ont pas empêché l'exécution des dix cellules.

Pas de répétition des suites météo/barrages/copies déjà validées. Les modifications de cette étape sont limitées au module EDA, au chemin/config mensuels, aux tests et à la présentation/documentation. Aucune donnée source ou table intermédiaire remplacée.

## Clôture de phase et publication

| Tâche | Preuve | État technique |
|---|---|---|
| M01-01 | docs/m01_01_checks.md ; copies, manifest et registre | VALIDE, approuvée utilisateur |
| M01-02 | docs/m01_02_checks.md ; météo quotidienne et QA | VALIDE, approuvée utilisateur |
| M01-03 | docs/m01_03_checks.md ; barrages et QA | VALIDE, approuvée utilisateur |
| M01-04 | présent bilan ; mois complets, QA et notebook exécuté | VALIDE, attente approbation |

**Jalon M01 : GO technique.** Données préparées et EDA reproductibles, entrée mensuelle disponible, pas de blocage critique. Limites maintenues : une maille météo, quatre mois de barrages et lacune du 8 novembre, origine des tableaux non réauditée cellule par cellule, aucune bande Sentinel ni donnée d'allocation réelle. MVP non terminé.

Avancement : **MVP 8/28 (28,57 %), V1 0/19 (0 %)**. Liste de fichiers et commandes manuelles préparées dans `docs/m01_release_plan.md`, message `feat: add reproducible data pipeline and exploratory analysis`. Aucun commit/push M01 par l'agent.

Préparation Git finale : **28 fichiers candidats**, données/exports/runtime exclus ; recherche ciblée de signatures de clés privées/tokens sans correspondance (aucune valeur sensible imprimée). Ces contrôles de préparation ne constituent pas une opération Git modificatrice ni une garantie exhaustive de sécurité.

**Prochaine action exacte : attendre validation explicite de M01-04 et de la clôture M01 ; l'utilisateur effectue ensuite le commit/push et en confirme la réussite avant mise à jour du statut de publication. M02-01 (implémenter SPI-3) uniquement après autorisation distincte.**
