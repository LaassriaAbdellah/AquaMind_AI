# M02-01 — implémentation SPI-3, 18/12/2026

**VALIDE techniquement, attente validation utilisateur. Jalon M02 NON_ATTEINT (1/4 tâches).** L'implémentation est vérifiée ; la validation climatologique M02-02, la table/classes M02-03 et le gel de phase M02-04 ne sont pas réalisés.

## Publication précédente

M01 validée et publication GitHub réussie confirmées par l'utilisateur. HEAD local lu sans modification : `5c7e20f49a8098939e4ce328a85792c0c94b4f6b`. Réussite distante enregistrée sur sa confirmation, sans tentative réseau Git ni commande modificatrice. L'état Git initial était propre.

## Commandes réellement exécutées

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_spi.py
.\.venv\Scripts\python.exe -X utf8 -m aquamind.features.spi
```

Dernier résultat : **10 passed in 2.30s**. Tests essentiels : cumuls non centrés, premiers mois incomplets, mois absent et couverture incomplète, source non modifiée, dates invalides/doublons/pluie négative refusés, changement des valeurs post-2010 sans effet sur calibration/indices antérieurs, rechargement JSON identique, références dégénérées sans score inventé, exemple analytique Gamma exponentielle avec masse zéro, résultat fini et bornage signalé en cas limite.

Les données de test sont fictives et isolées. Aucune suite M00/M01 relancée, aucun histogramme/diagnostic d'adéquation anticipé. La commande a été relancée après ajout de l'empreinte de référence à l'identifiant pour vérifier le résultat final reproductible.

## Résultats réels

| Élément | Résultat |
|---|---|
| Entrée | data/processed/climate_monthly.csv, 528 mois ; SHA-256 conforme à M01 : `5c475aabcc56c072c9fb2cb1595524cd7f8760ab98233dac7cbe1f1e25d7af4f` |
| Référence | 1981-01 à 2010-12, pluie seule, cumul sur trois mois ; Gamma MLE sur positifs, loc=0 |
| Ajustements | 12 ajustements avec paramètres finis/positifs, statut logiciel ok |
| Effectifs | 29 cumuls pour janvier/février ; 30 pour chacun des autres mois ; zéro cumul exactement nul dans la référence |
| Scores | **526 finis**, deux manquants attendus (1981-01 et 1981-02) |
| Plage calculée | **−2,940830 à +5,320033**, bornage CDF activé 0 fois |
| Exemple de calcul | Mars 1981 : cumul 67,02 mm, SPI-3 −0,707623 |
| Calibration | `spi3-gamma-mle-v1-3b63d37eead02c1e`, SciPy 1.17.1, méthode/version/empreinte de référence conservées |
| Dernière exécution | 2026-12-18T16:04:34.260157+00:00 |

Sorties locales sous `artifacts/reports/spi3/` : calibration.json, implementation_values.csv et implementation_summary.json. Le JSON sauvegardé/rechargé reproduit exactement la table calculée. Aucun input, rapport EDA ou fichier brut modifié. La trace de calcul est une preuve d'implémentation, pas le dataset métier `drought_monthly.csv` ni un modèle prédictif.

## Choix et limites

Calculs et références primaires détaillés dans `docs/spi3_method.md`. Les fonctions accumulate_rainfall, fit_spi3 et transform_spi3 sont réutilisables indépendamment du lancement CLI. Le MVP refuse plusieurs grid_id dans un même appel pour empêcher une calibration spatiale implicite. Aucune dépendance ajoutée.

La CDF utilise la masse q des zéros : H=q+(1−q)G, convention H(0)=q. Épsilon 10⁻¹⁰ pour éviter les infinis, activation marquée suspecte. Les cas entièrement nuls, positifs constants, insuffisants ou d'ajustement instable restent explicitement non calculables. Garde-fous de tentative de fit : 20 valeurs valides, 10 positives ; il ne s'agit pas d'une validation statistique d'effectif.

Les valeurs à l'intérieur de 1981–2010 sont calculées rétrospectivement par rapport à la référence entière, pas présentées comme des prévisions disponibles dans le passé. Les futurs backtests prédictifs portent sur 2011 et après. L'invariance aux observations futures est testée ; aucun réglage post-2010, aucune variable température ni donnée barrage ne participe au SPI.

**Limite importante :** la fin août 2023 atteint +5,320033 dans ce calcul Gamma. Ce score est conservé, sans déduire une rareté validée. M02-02 doit encore examiner adéquation des distributions, extrêmes et effectifs limités (29/30) ; aucune validation externe, classification de sécheresse, probabilité prédictive ou précision de modèle n'est revendiquée.

Fichiers créés : src/aquamind/features/spi.py, tests/test_spi.py, docs/spi3_method.md et présent bilan. README.md, INTERVIEW_PREPARATION.md et PROGRESS.md mis à jour. Aucun notebook M01 publié modifié, aucune opération Git modificatrice.

Avancement : **MVP 9/28 (32,14 %), V1 0/19 (0 %)**. **Prochaine action exacte : attendre validation explicite de M02-01, puis M02-02 — valider la climatologie.**
