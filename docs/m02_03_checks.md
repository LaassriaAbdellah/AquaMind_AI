# M02-03 — Table mensuelle finale SPI-3

Date : 18/12/2026. M02-02 approuvée par l'utilisateur avec ses réserves scientifiques. M02-03 seule réalisée ; attente de validation avant M02-04. Aucun commit ni push.

## Livraison et reproduction

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.features.drought
.\.venv\Scripts\python.exe -m pytest -q tests/test_drought.py
```

Le module lit les résultats M01/M02 existants et appelle uniquement `transform_spi3`, jamais `fit_spi3`. Il ne relance ni ingestion, ni EDA, ni bootstrap. Aucune dépendance ajoutée. Fonctions réutilisables : `classify_spi`, `build_drought_monthly`, `read_drought_monthly`, `run_drought_monthly`.

Sorties UTF-8 locales :

- `data/processed/drought_monthly.csv` : observations mensuelles, SPI non arrondis, classes, qualité et référence de calibration.
- `data/processed/drought_monthly.metadata.json` : version du schéma et du dataset, checksum CSV, fichiers d'entrée/checksums, classes, règles de revue, unités, provenance NASA, licences/versions inconnues conservées et limites.

Version : `drought-monthly-v1-a5a58802b94cf6d2`. SHA-256 CSV : `6a5002244a660a14fb3cfe8e075d0fc46c1c75504783a9ed6cb3543879c29259`. Dernière génération UTC : `2026-12-18T21:55:20.668783+00:00`. L'identifiant dépend de la version du schéma/politique et des hashes des cinq entrées ; le hash CSV décrit le contenu exact. Le timestamp de génération est seulement dans les métadonnées : il ne change pas le CSV lors d'une réexécution identique. Une évolution de politique nécessite une nouvelle version du schéma.

CSV retenu pour le MVP : aucune dépendance Parquet nécessaire. Les données et métadonnées restent exclues de Git suivant la politique existante ; le code, les conventions et les empreintes dans ce rapport rendent l'export identifiable et reproductible localement, sans prétendre qu'il est déjà publié.

## Classes et indicateur mensuel

Seuils issus du [guide WMO SPI, tableau 1, page imprimée 4](https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf). Les intervalles sont explicités pour les scores continus, sans arrondi préalable ni trous entre les bornes.

| SPI non arrondi | `spi_class` | Effectif réel |
|---|---|---:|
| SPI ≤ −2 | `extremely_dry` | 10 |
| −2 < SPI ≤ −1,5 | `severely_dry` | 24 |
| −1,5 < SPI ≤ −1 | `moderately_dry` | 43 |
| −1 < SPI < 1 | `near_normal` | 349 |
| 1 ≤ SPI < 1,5 | `moderately_wet` | 53 |
| 1,5 ≤ SPI < 2 | `very_wet` | 25 |
| SPI ≥ 2 | `extremely_wet` | 22 |
| SPI absent | null | 2 |

`is_drought` est un booléen nullable : vrai si SPI ≤ −1, faux si SPI > −1, null si le score est absent. **77 mois**, pas 77 épisodes indépendants. Ce champ ne segmente pas les événements de sécheresse du guide WMO (début, durée et fin) ; il fournit le seuil mensuel prévu pour la future évaluation. Un classement n'est ni une probabilité ni une validation de la pluie.

## Qualité et signalements conservateurs

Les colonnes de qualité sont des **métadonnées rétrospectives de revue**. Elles ne servent pas d'entrées ML, ne sélectionnent pas les dates d'évaluation et ne déclenchent aucune exclusion. En particulier, elles peuvent dépendre du SPI observé ou de l'audit ultérieur du 27 juin 2023 ; les employer pour prévoir une cible créerait un risque de fuite. La disponibilité opérationnelle d'une observation n'est pas établie par son mois.

- `extreme_spi` : |SPI| ≥ 2, seuil de revue explicite aligné sur les deux classes extrêmes, pas nouveau test d'erreur.
- `outside_reference_range` : cumul inférieur au minimum ou supérieur au maximum des cumuls **du même mois final de référence**, sans modifier le cumul ni la calibration. Seize mois concernés.
- `reviewed_event_in_window` : fenêtre incluant la pluie du 27/06/2023 identifiée dans l'audit M02-02. Propagation aux mois finaux juin, juillet et août 2023, sans utiliser de pluie future dans leurs cumuls. Les dates d'événements revus viennent du rapport existant, sans nouvelle acquisition.
- `independent_confirmation_required` : OU des trois critères précédents, soit **35 lignes**. C'est une priorité de vérification, pas un diagnostic d'erreur. Faux ne signifie pas validé indépendamment ; un score absent n'est pas évalué par les deux critères numériques.
- `calibration_warning` : mois final février/mars, alertes AD brutes M02-02 malgré absence de rejet après Holm. **88 lignes calendaires**, dont février 1981 sans SPI ; cette réserve relève de l'ajustement, pas d'une erreur de chaque observation.
- `cdf_clipped` : signal du calcul M02-01 conservé ; aucune activation réelle ici et aucun nouveau bornage ajouté.

`quality_flag` vaut `missing` si le SPI est absent ; sinon `suspect` si le calcul existant, la calibration ou les critères de revue portent une réserve ; sinon `ok`. Les raisons sont cumulées dans `quality_notes`. Une ligne `suspect` conserve score, classe et indicateur de sécheresse. `ok` signifie seulement que les contrôles implémentés passent.

Résultat : **407 `ok`, 119 `suspect`, 2 `missing`**. Les différentes causes se recouvrent ; leurs effectifs ne doivent pas être additionnés. Les mois de janvier/février 1981 gardent un cumul/SPI/classe/indicateur null, avec respectivement un et deux mois valides dans leur fenêtre ; aucune imputation.

## Calibration, extrêmes et traçabilité

Calibration inchangée : `spi3-gamma-mle-v1-3b63d37eead02c1e`, référence **1981–2010**, SHA-256 `2c31076eabca532cad28d8fa71b234255e6d02adca2fccad37a1c05d1ea0a4c2`. Tous les SPI, pluies et cumuls sont comparés à la trace M02-01. Les cinq entrées (mensuel, calibration, rapport de validation, diagnostics et registre de sources) sont contrôlées avant/après l'export. Les données originales et les anciens rapports ne sont pas réécrits.

| Date | SPI conservé | Classe | Qualité et confirmation |
|---|---:|---|---|
| Janvier 1995 | −2,940830246756002 | `extremely_dry` | `suspect`, confirmation requise, incertitude de queue |
| Août 2023 | +5,320032905874615 | `extremely_wet` | `suspect`, confirmation requise, hors référence et événement revu |

Les 528 lignes couvrent janvier 1981–décembre 2024 pour une maille de Marrakech ; 526 SPI sont finis. Les pluies sont en mm, le SPI sans unité. Le registre NASA et ses hashes sont inclus dans les métadonnées. Le long export fournit les pluies ; le court permet le contrôle du chevauchement, sans constituer une référence indépendante. La faible taille de référence et les limites de queue M02-02 restent applicables. Aucune probabilité extrême, réserve de barrage ou performance prédictive n'est déduite de ces classes. Ces 528 mois ne sont pas l'effectif ML après retards et splits.

## Vérifications réellement exécutées

- `pytest -q tests/test_drought.py` : **4 passed in 4.87s** après finalisation de la priorité `missing` pour toute calibration indisponible. Bornes continues et valeurs manquantes ; calendrier avec trou et propagation des fenêtres de revue ; conservation des entrées/calibration/scores ; aller-retour CSV de labels, notes et booléen nullable ; signalement hors référence conservant score et classe. Fixtures explicitement fictives, jamais exportées comme observations.
- Exécution réelle du module : export puis relecture/comparaison réussis. Contrôle des hashes et égalité avec les scores M02-01 ; calibration conservée. La génération finale via `run_drought_monthly` reproduit exactement le checksum du premier CSV.
- Contrôle de la table exportée : clé unique, mois ordonnés, absence de faux labels/booléens sur les SPI manquants, seuil ≤ −1, trois mois valides pour chaque SPI calculable et signalements correctement associés au statut `suspect` : PASS.
- Aucune suite antérieure relancée ; aucun nouveau bootstrap, téléchargement ou test ML. M02-04 (gel et bilan de phase) reste non commencée.

Critères M02-03 satisfaits. MVP **11/28 (39,29 %)**, V1 **0/19 (0 %)**. M02 **NON_ATTEINT**, 3/4 tâches techniques. Attendre validation explicite avant **M02-04 — tester et figer**.
