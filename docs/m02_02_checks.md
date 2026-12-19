# M02-02 — Validation climatologique du SPI-3

Date : 18/12/2026. Périmètre : une maille NASA proche de Marrakech, précipitations uniquement. **Validation technique de l'étape avec réserves scientifiques** ; aucune certification des probabilités extrêmes. M02-01 approuvée par l'utilisateur ; M02-03 non commencée.

## Méthode et reproductibilité

Depuis la racine, après les sorties M01 et M02-01 :

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.features.spi_validation
.\.venv\Scripts\python.exe -m pytest -q tests/test_spi_validation.py
```

Aucune dépendance ajoutée. Les fonctions `fit_diagnostic`, `extreme_diagnostic`, `validation_figures` et `validate_spi_climatology` sont réutilisables. Sorties locales exclues de Git sous `artifacts/reports/spi3/validation/` : `gamma_diagnostics.csv`, `summary.json`, `index.html` et quatre figures interactives avec bundle JavaScript local (histogrammes/densités, Q–Q, chronologie SPI, queues des deux extrêmes). La table métier et les classes restent réservées à M02-03.

La calibration **1981–2010 est conservée**, ID `spi3-gamma-mle-v1-3b63d37eead02c1e`. Son fichier reste identique octet pour octet : SHA-256 `2c31076eabca532cad28d8fa71b234255e6d02adca2fccad37a1c05d1ea0a4c2`. Le hash mensuel M01 et l'empreinte des cumuls de référence sont contrôlés. Les scores recalculés avec les paramètres figés sont comparés à la trace M02-01 ; celle-ci n'est pas réécrite. Aucun extrême supprimé, corrigé ou écrêté.

Pour chaque mois de fin de fenêtre : effectif, masse zéro, paramètres Gamma, dispersion, distance Kolmogorov–Smirnov (descriptive seulement), Anderson–Darling (AD), p-value par bootstrap paramétrique et correction de Holm sur les douze diagnostics. AD examine l'écart global à la distribution en donnant du poids aux queues. La p-value KS standard n'est pas utilisée : ses hypothèses ne conviennent pas aux paramètres estimés sur le même échantillon.

Le bootstrap AD utilise **499 réplications par mois**, graine `20261218 + mois`. Seul `loc=0` est connu ; forme et échelle sont réestimées sur chaque réplication. Fixer les paramètres déjà estimés rendrait ce test inadapté. Ces réplications sont un **SCÉNARIO FICTIF STATISTIQUE**, distinct des observations. Avec 499 réplications, résolution p=0,002 ; ce contrôle est un dépistage reproductible, pas une estimation précise près d'un seuil. L'erreur Monte-Carlo fournie est une approximation binomiale ; sa valeur nulle à p=1 ne signifie pas absence d'incertitude.

Référence primaire : [SciPy goodness_of_fit](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.goodness_of_fit.html). Interprétation du SPI et prudence sur les longues périodes de retour : [guide WMO du SPI](https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf).

## Douze ajustements de référence

| Mois final | n | Distance KS | AD | p bootstrap | p Holm |
|---|---:|---:|---:|---:|---:|
| Janvier | 29 | 0,094 | 0,336 | 0,510 | 1,000 |
| Février | 29 | 0,205 | 0,831 | **0,038** | 0,418 |
| Mars | 30 | 0,169 | 0,985 | **0,012** | 0,144 |
| Avril | 30 | 0,092 | 0,338 | 0,528 | 1,000 |
| Mai | 30 | 0,078 | 0,180 | 0,940 | 1,000 |
| Juin | 30 | 0,096 | 0,200 | 0,888 | 1,000 |
| Juillet | 30 | 0,076 | 0,217 | 0,854 | 1,000 |
| Août | 30 | 0,151 | 0,622 | 0,120 | 1,000 |
| Septembre | 30 | 0,129 | 0,421 | 0,316 | 1,000 |
| Octobre | 30 | 0,096 | 0,317 | 0,562 | 1,000 |
| Novembre | 30 | 0,072 | 0,106 | 1,000 | 1,000 |
| Décembre | 30 | 0,094 | 0,245 | 0,760 | 1,000 |

Janvier/février perdent chacun le premier cumul incomplet de 1981. Aucun cumul de référence exactement nul : q=0 pour les douze mois. Les histogrammes montrent les cumuls observés face à la densité figée ; les Q–Q comparent leurs quantiles et rendent les écarts centraux et de queue inspectables sans multiplier les graphiques.

**Février et mars donnent une alerte au seuil brut de 5 %. Aucun mois n'est rejeté après Holm** (minimum corrigé 0,144). Holm contrôle les fausses alertes de la famille de douze tests et reste applicable sans indépendance entre les mois. Cela n'efface pas les alertes brutes et ne prouve pas que la Gamma soit la vraie distribution. En particulier, les petits effectifs limitent la puissance dans les queues.

Sur la référence, les moyennes SPI par mois vont de −0,0139 à +0,0071 et les écarts-types échantillonnaux de 1,0114 à 1,0193. Ce centrage est cohérent avec l'ajustement sur ces mêmes données ; **ce n'est pas une validation indépendante**. Les réplications supposent des années de référence indépendantes pour chaque mois ; une éventuelle dépendance interannuelle n'est pas modélisée. Les fenêtres des mois voisins se chevauchent : 358 cumuls de référence ne sont pas 358 saisons indépendantes.

## Extrême sec : janvier 1995, SPI −2,940830

Fenêtre **novembre 1994–janvier 1995** : 9,65 + 1,65 + 0,05 = **11,35 mm**, couverture complète. Les 92 jours du fichier NASA long reproduisent exactement ce total à la tolérance numérique de 1e-8 mm. Plus forte pluie de la fenêtre : 7,53 mm le 04/11/1994. Le fichier court commence en 2000, donc ne peut pas corroborer cette fenêtre.

Référence des fenêtres finissant en janvier : 29 valeurs, moyenne 118,114 mm, maximum 214,11 mm. Le cumul étudié est le **minimum observé dans cette référence**, environ 90,4 % sous sa moyenne. Son score négatif est cohérent avec un déficit pluviométrique hivernal marqué à cette maille ; aucune cause météorologique précise n'est établie.

La Gamma attribue une probabilité basse de 0,001637, alors que la résolution empirique indicative 1/(n+1) est 0,0333. Le score repose donc sur une hypothèse de queue même pour ce minimum présent dans la référence. Le retrait temporaire de chacune des années, uniquement pour sensibilité, donne un SPI entre **−3,608 et −2,883** ; ce n'est pas un intervalle de confiance. Retirer l'extrême de sa calibration modifie son poids : aucune suppression n'est appliquée au calcul livré.

## Extrême humide : août 2023, SPI +5,320033

Fenêtre **juin–août 2023** : 112,54 + 2,48 + 8,06 = **123,08 mm**, couverture complète. Les deux exports NASA reproduisent chacun ce cumul sur 92 jours. Ils contiennent tous deux **101,74 mm le 27/06/2023**, soit environ 82,7 % du cumul trimestriel. Ce jour explique l'essentiel du cumul et donc du score élevé. Les deux fichiers proviennent de la même source maillée : leur concordance n'est pas une validation météorologique indépendante.

Référence des fenêtres finissant en août : 30 valeurs, moyenne **9,905 mm**, maximum **32,80 mm**. Le cumul 2023 représente **12,43 fois la moyenne et 3,75 fois le maximum** : la saison estivale habituellement peu arrosée amplifie sa position relative. Les paramètres d'août sont forme 1,472149 et échelle 6,728258 mm ; la Gamma extrapole très loin au-delà du domaine effectivement observé en référence.

La survie Gamma vaut environ **5,19×10⁻⁸**. Vérification numérique : `norm.isf(gamma.sf(...))` donne +5,320032905988, contre +5,320032905875 pour le calcul initial, différence **1,14×10⁻¹⁰**. Le +5,320 n'est donc pas expliqué par une perte numérique de précision ni par le bornage de la CDF (inactif). Une résolution empirique 1/31≈0,0323 ne peut confirmer cette très faible probabilité modélisée. **Ne pas convertir cette quantité en période de retour, probabilité prédictive ou certitude d'un événement réel exceptionnel.**

La sensibilité au retrait temporaire d'une année de référence donne **+5,222 à +5,788** (pas un intervalle de confiance). Cela montre que le caractère très élevé persiste dans ces ajustements voisins ; cela ne valide pas la famille Gamma ni la pluie quotidienne elle-même. Une pluie intense réelle et une erreur/biais de la donnée maillée sont des explications possibles, non départagées. Une station ou un produit indépendant, à couverture compatible, serait nécessaire pour les examiner. Aucun nouvel historique indépendant n'a été acquis.

## Décision, vérifications et limites

- Conserver les douze Gamma et la période prescrite, avec réserves explicites sur février/mars et surtout sur les queues ; ne pas choisir une autre distribution en fonction de l'extrême du test 2023.
- Préserver tous les scores. Les analyses 2011–2024 restent descriptives : elles ne servent ni à recalibrer, ni à choisir les transformations, ni à régler les futurs modèles. Les ajustements temporaires du bootstrap et de sensibilité restent exclusivement dans la référence et ne remplacent jamais le JSON de production.
- La chronologie conserve les alternances humides/sèches et distingue la référence rétrospective des années suivantes. Un mois SPI compare des saisons équivalentes ; son signe ne mesure ni le remplissage ni une pénurie et n'implique aucune relation démontrée avec les barrages 2026.
- Tests ciblés réellement exécutés : **3 passed in 2.26s**, correction de Holm, calcul analytique de queue et sensibilité sans mutation, exécution du bootstrap sur fixture explicitement fictive. Aucun test M01/M02-01 répété.
- Exécution réelle du module : douze diagnostics, quatre figures, audit des deux fenêtres brutes, comparaison des scores et intégrité de calibration réussis. Contrôle structurel des exports HTML et des fichiers locaux ; aucune inspection visuelle manuelle revendiquée.

Critères ROADMAP M02-02 satisfaits : effectifs/diagnostics/graphes disponibles, anomalies et limites documentées, pas de validation externe prétendue. **M02 reste NON_ATTEINT, 2/4 tâches techniques réalisées.** Attendre validation explicite avant M02-03 — générer la table mensuelle.
