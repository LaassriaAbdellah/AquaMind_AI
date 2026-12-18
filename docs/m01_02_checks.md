# M01-02 — normalisation météo du 18/12/2026

**Statut : VALIDE techniquement, attente validation utilisateur.** Jalon M01 NON_ATTEINT (2/4 tâches). Sortie quotidienne préparée pour les traitements futurs, pas un dataset supervisé déjà construit.

## Commandes réellement exécutées

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.data.weather
.\.venv\Scripts\python.exe -m pytest -q tests/test_weather.py tests/test_contracts.py
```

Résultat des tests ciblés : **16 passed in 2.62s**. Cas essentiels : conversion date/numérique et année bissextile, -999/blanc/non-numérique/infini vers null, doublons identiques supprimés, doublons conflictuels et dates invalides rejetés, comparaison du chevauchement, conflit conservant la source longue et signalé, jours absents explicités sans interpolation, valeurs suspectes préservées. Contrat quotidien existant également vérifié ; aucun test d'environnement ou copie brute relancé. Les données de tests sont des fixtures fictives, jamais exportées comme observations.

La commande de normalisation a été exécutée puis relancée après finalisation du traitement des trous optionnels et ajout des plages de valeurs au rapport. Dernier rapport : `artifacts/reports/weather_normalization.json`, UTC `2026-12-18T14:49:42.026904+00:00`. La sortie CSV est relue par la commande, validée par le contrat et comparée au DataFrame produit.

## Résultats réels

| Contrôle | Résultat |
|---|---|
| Entrées brutes | NASA 1981–2024 : 16 071 lignes ; NASA 2000–2024 : 9 132 lignes ; SHA-256 conformes à l'inventaire M00 |
| Dates | ISO YYYY-MM-DD, jours LST ; 1981-01-01 à 2024-12-31 |
| Sortie | `data/interim/climate_daily.csv` : **16 071 lignes uniques** grid_id/date, une maille Marrakech |
| Chevauchement | **9 132 jours**, 2000-01-01 à 2024-12-31 |
| Pluie/température communes | **0 écart**, 0 désaccord de manque ; différence absolue maximale **0,0** pour chaque variable |
| Doublons internes aux entrées | 0 ; aucune ligne supprimée dans les données fournies |
| Trous temporels | 0 dans chaque entrée ; 0 jour manquant ajouté à la sortie |
| Sentinelles/blancs/numériques invalides/infinis | 0 dans toutes les variables disponibles des fichiers fournis |
| Qualité | 16 071 lignes `ok` selon les contrôles implémentés ; 0 suspecte ou manquante dans leur couverture attendue |
| Manquants des variables principales | pluie 0 ; température moyenne 0 |
| Variables supplémentaires | 9 132 jours disponibles ; **6 939 valeurs nulles par variable avant 2000**, statut `not_provided`, sans imputation |

SHA-256 du CSV produit : `e47d9df0c28745c0e98422a6bb0a235f47e14681e25d59736e52ca0fcb73739e`.

| Variable | Unité par jour LST | Minimum | Maximum |
|---|---|---:|---:|
| rain_mm | mm | 0,0 | 101,74 |
| temp_c | °C | 0,09 | 36,5 |
| temp_min_c | °C | -4,22 | 29,49 |
| temp_max_c | °C | 4,77 | 45,35 |
| rh_pct | % | 10,03 | 96,16 |
| wind_ms | m/s | 0,72 | 8,01 |
| solar_mj_m2_day | MJ/m²/j | 2,26 | 32,84 |

Les unités fournies sont déjà conformes : aucun facteur numérique appliqué, pas de conversion arbitraire en Kelvin ou pluie mensuelle. Les cinq variables supplémentaires sont décrites uniquement sur 2000–2024.

## Choix et limites

- La pluie et la température moyenne du long fichier sont conservées sur ses dates. Le fichier court enrichit la table par date, sans dupliquer le chevauchement. Un désaccord potentiel est rapporté et signalé ; les valeurs ne sont ni moyennées ni remplacées silencieusement. Une valeur manquante de la source longue n'est pas complétée par celle de la courte.
- Les anomalies finies sont gardées avec notes ; contrôles physiques élémentaires et bornes thermiques de dépistage larges [-90,60] °C, sans prétention de modèle local d'anomalies. `ok` ne constitue pas une validation indépendante des estimations NASA.
- Aucun original, fichier brut, manifest M01-01 ou inventaire M00 modifié. Deux hashes bruts contrôlés par le pipeline, sans reprendre l'audit complet des neuf entrées ni les XLSX.
- Aucune imputation, standardisation apprise, agrégation mensuelle, construction de features ou entraînement. Les 16 071 jours ne sont pas un effectif ML mensuel. Les variables optionnelles avant 2000 restent indisponibles.

Créés : `src/aquamind/data/weather.py`, `tests/test_weather.py`, présent rapport. Mis à jour : README.md, docs/data_contracts.md (quatre champs de provenance/qualité ajoutés à la première sortie météo), INTERVIEW_PREPARATION.md, PROGRESS.md. Aucune dépendance ajoutée ; aucune opération Git modificatrice.

**Prochaine action exacte : attendre validation explicite de M01-02, puis M01-03 — normaliser et contrôler les barrages.**
