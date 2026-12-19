# SPI-3 — calcul réutilisable et présentation technique

## Ce que l'indice mesure

Le SPI-3 situe le cumul de pluie des trois derniers mois dans une distribution climatique de référence. Il décrit un déficit ou un excès de précipitations, pas la réserve d'un barrage, le rendement agricole ni une probabilité prédictive. La pluie est la seule entrée ; température et variables supplémentaires n'interviennent pas dans cette définition.

Le [guide SPI WMO n°1090 (2012)](https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf), notamment les sections 3 et 6, décrit l'ajustement d'une distribution des précipitations puis sa normalisation. Le choix Gamma à deux paramètres est celui du protocole AquaMind demandé ; l'optimisation utilise l'[estimation MLE SciPy avec paramètres fixés](https://docs.scipy.org/doc/scipy-1.17.0/reference/generated/scipy.stats.rv_continuous.fit.html) et la [CDF Gamma SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.gamma.html).

## 1. Cumuler trois mois consécutifs

Pour le mois de fin **t** :

\[
R_3(t)=P(t-2)+P(t-1)+P(t)
\]

P est une pluie mensuelle complète en mm. Le calendrier est réindexé par mois : une ligne absente ne fait pas glisser artificiellement la fenêtre sur un mois plus ancien. Il faut trois pluies disponibles et valides. Une couverture de pluie inférieure à 100 % ou un indicateur pluie différent de `ok` rend le mois indisponible ; température manquante sans manque de pluie ne bloque pas le calcul.

Exemple réel : janvier–mars 1981 = **7,19 + 27,16 + 32,67 = 67,02 mm**. Janvier et février 1981 n'ont pas trois mois disponibles ; leurs cumuls et SPI restent manquants. Aucun zéro inventé pour novembre/décembre 1980.

## 2. Ajuster douze climats de référence

`fit_spi3` sélectionne **1981-01 à 2010-12 avant le cumul**, puis ajuste une distribution pour chaque mois de fin : tous les cumuls finissant en janvier ensemble, tous ceux finissant en février ensemble, etc. Comparer août directement à janvier mélangerait deux saisons très différentes.

Sur les cumuls strictement positifs, ajustement Gamma par maximum de vraisemblance : `gamma.fit(positive, floc=0, method="MLE")`. On estime une forme **α>0** et une échelle **θ>0** ; la position reste exactement zéro. L'ajustement maximise la vraisemblance des valeurs positives de référence, sans utiliser validation/test ni déplacer artificiellement le support. Paramètres, méthode, version SciPy, effectifs, probabilité de zéro et empreinte des données de référence sont sauvegardés.

En pratique : janvier et février ont **29 cumuls** disponibles ; les dix autres mois en ont **30**. Le fichier commence en janvier 1981, donc les deux premières fenêtres ne sont pas fabriquées. Cette perte est documentée et prise en compte dans les diagnostics M02-02, en particulier pour les extrêmes.

Garde-fous implémentés et enregistrés : au moins 20 cumuls valides et 10 positifs pour tenter l'ajustement, variation positive non dégénérée, paramètres finis/strictement positifs. Ce sont des garde-fous logiciels, pas une certification de suffisance statistique. Une référence entièrement nulle, constante sur ses valeurs positives, insuffisante ou numériquement instable renvoie un statut explicite ; aucun SPI n'est inventé pour ce mois.

## 3. Traiter séparément les zéros

La Gamma continue ne porte pas de masse ponctuelle en zéro. On calcule :

\[
q=\frac{\text{nombre de cumuls de référence exactement nuls}}{\text{nombre de cumuls de référence valides}}
\]

Puis, avec G la fonction de répartition de la Gamma positive :

\[
H(x)=q+(1-q)G(x),\quad x\geq0
\]

Convention retenue : **H(0)=q**, CDF au bord droit de la masse à zéro, sans randomisation ni correction au milieu de cette masse. Plusieurs zéros ont alors le même SPI ; la transformation n'est pas parfaitement continue lorsque q>0. Si les zéros dominent, l'interprétation des valeurs et des extrêmes demande des précautions. Dans les données réelles actuelles, aucun cumul de trois mois de référence n'est exactement nul (q=0 pour les douze mois) ; le chemin q>0 est couvert par des tests analytiques fictifs.

## 4. Passer à une échelle normale

\[
SPI_3(t)=\Phi^{-1}(H(R_3(t)))
\]

Φ⁻¹ est l'inverse de la CDF normale standard. Un cumul situé vers le centre donne un SPI proche de zéro ; des valeurs négatives signalent des cumuls relativement faibles, des positives des cumuls relativement élevés. Il ne s'agit pas du simple z-score `(pluie − moyenne)/écart-type` des pluies brutes, généralement asymétriques.

Pour éviter ±inf à H=0 ou H=1, H est bornée numériquement à **[10⁻¹⁰, 1−10⁻¹⁰]**. Toute activation est signalée par `cdf_clipped=true`, `quality_flag=suspect`, `quality_notes=numerical_cdf_clipping`. Cela n'améliore pas l'information disponible dans les queues de distribution et ne constitue pas un intervalle de confiance. Aucun bornage n'a été activé sur l'exécution réelle actuelle.

Dans l'exemple réel de mars 1981, le cumul de **67,02 mm** donne un SPI calculé de **−0,707623**, avec les paramètres du mois de mars. Ce résultat est une illustration d'implémentation ; les diagnostics d'adéquation du modèle de référence restent à faire.

## 5. Figer la calibration pour éviter la fuite temporelle

- `accumulate_rainfall` utilise uniquement le mois courant et ses deux précédents : fenêtre non centrée.
- `fit_spi3` exclut les observations hors 1981–2010 avant tout ajustement et ne règle aucun paramètre sur 2011–2024.
- `transform_spi3` reçoit une calibration déjà construite et ne réajuste jamais les distributions.
- Les tests remplacent les pluies post-2010 par des valeurs extrêmes : paramètres/identifiant de calibration et SPI historiques restent identiques. Le rechargement JSON reproduit exactement les résultats.
- Les SPI affichés **dans** 1981–2010 sont des indices rétrospectifs rapportés à toute cette référence ; ils ne sont pas présentés comme des prévisions qui auraient été disponibles à leur date. Les évaluations prédictives futures commenceront après la référence, selon les splits déjà définis.

Les paramètres enregistrés ne changent pas parce que de nouvelles observations arrivent. Une modification de méthode, période ou source doit créer une nouvelle calibration/version, pas réécrire les résultats historiques silencieusement.

## Frontière de M02-01

Livrés en M02-01 : fonctions pures, calibration JSON versionnée et trace de calcul pour revue dans `artifacts/reports/spi3/`. La trace n'est pas le dataset métier final `drought_monthly.csv`. Pas de classes, de prévision ni d'évaluation ML dans cette étape. Les diagnostics M02-02 sont présentés ci-dessous ; M02-03 produira la table métier/classes après approbation ; M02-04 vérifiera et figera la phase.

La plage calculée actuelle atteint **+5,320033 en août 2023** : elle n'est pas écrêtée et ne doit pas être présentée comme une estimation validée d'un événement de rareté extrême.

## Validation climatologique M02-02

La référence 1981–2010, les douze paramètres et tous les scores restent inchangés. Le module `aquamind.features.spi_validation` fournit histogrammes/densités et Q–Q pour les douze mois, chronologie et diagnostic des queues. Il contrôle les effectifs (29/30), les hashes et la reproduction des scores. Anderson–Darling utilise un bootstrap paramétrique de 499 réplications par mois avec réestimation de forme/échelle, `loc=0` connu, puis correction de Holm sur les douze tests. Ces réplications sont un SCÉNARIO FICTIF STATISTIQUE, distinct des observations. La distance KS est descriptive, sans p-value standard sur des paramètres estimés.

Février (p brute 0,038) et mars (0,012) présentent des alertes ; aucun rejet après Holm à 5 % (minimum 0,144). La non-détection ne prouve pas l'adéquation : faible puissance avec 29/30 ans, queues peu observées, indépendance interannuelle supposée par le bootstrap. Aucun choix de distribution n'est fait à partir des années post-référence. [Documentation primaire SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.goodness_of_fit.html).

Le minimum **−2,940830 en janvier 1995** correspond à 11,35 mm sur novembre–janvier (moyenne de référence 118,114 mm). Le maximum **+5,320033 en août 2023** correspond à 123,08 mm sur juin–août (moyenne de référence 9,905 mm, maximum 32,80 mm), dont 101,74 mm enregistrés le 27 juin. Les cumuls sont reproduits depuis les fichiers bruts et les couvertures complètes. La transformation par la survie Gamma confirme le score humide à 1,14×10⁻¹⁰ près : l'extrême n'est pas un artefact numérique identifié.

Une concordance entre deux exports NASA ne constitue pas une validation indépendante. Le score humide extrapole largement hors de la référence ; la probabilité modélisée de queue 5,19×10⁻⁸ n'est pas une fréquence d'événement vérifiée. La sensibilité au retrait d'une année de référence donne respectivement [−3,608 ; −2,883] et [+5,222 ; +5,788], sans constituer des intervalles de confiance. Ces réajustements temporaires ne changent jamais la calibration sauvegardée. On conserve les extrêmes et leur incertitude sans affirmer une cause météorologique vérifiée.

Résultats complets, douze diagnostics, traçabilité quotidienne et limites : [rapport M02-02](m02_02_checks.md). M02-02 a été approuvée avec ces réserves.

## Table métier M02-03

`aquamind.features.drought` applique la calibration sauvegardée et produit `data/processed/drought_monthly.csv` avec son fichier `.metadata.json`. Sept classes continues sont calculées sur le SPI non arrondi, avec indicateur mensuel nullable SPI ≤ −1. Les valeurs manquantes restent sans classe ni conclusion de sécheresse. Aucune nouvelle calibration, correction ou suppression de score n'est effectuée.

Les réserves sont portées par des colonnes distinctes : alerte de calibration février/mars, cumul hors de sa plage de référence, |SPI| ≥ 2, ou fenêtre incluant le jour pluvieux revu du 27 juin 2023. Les trois derniers critères définissent une priorité de confirmation indépendante, pas un rejet des données. La qualité `suspect` conserve le score et sa classe. Ces métadonnées sont rétrospectives : elles ne doivent pas servir de features prédictives ou à exclure les cibles difficiles des futures évaluations. Détails, bornes et résultats : [rapport M02-03](m02_03_checks.md). Le gel de phase attend l'autorisation M02-04.
