# AquaMind AI — Roadmap opérationnelle pour Codex

**Version 1.0 — 18 décembre 2026**  
Document directeur pour construire et suivre le projet de bout en bout. Lire aussi `AGENTS.md` (règles de travail) et `PROGRESS.md` (état réel, mis à jour en permanence). Ce document transforme le cahier des charges de référence en tâches testables.

## 1. Vision du produit

AquaMind AI est une plateforme d'aide à la décision sur les ressources hydriques au Maroc. Le pilote est le bassin du Tensift, avec une première analyse météo limitée à un point représentatif de Marrakech. L'application ne sera pas un simple chatbot : sa valeur principale est de combiner des **données réelles**, une **prévision évaluée** de sécheresse météorologique, une **visualisation des réserves** et des **simulations explicites de répartition de l'eau**. La version enrichie ajoute télédétection et assistant IA capable d'interroger les modules et de citer les preuves.

Le problème : anticiper le déficit pluviométrique et aider à comparer des décisions sous contraintes. Les destinataires sont étudiants/analystes, gestionnaires de bassin et conseillers agricoles, à titre d'aide à la décision, sans pilotage automatique d'ouvrages.

### Les trois usages

| Comprendre | Anticiper | Explorer les décisions |
|---|---|---|
| Examiner météo, séries SPI et données réelles des cinq barrages. | Prévoir SPI-3 du mois prochain et indiquer les limites du résultat. | Modifier offre/demandes hypothétiques, comparer répartitions, déficit et contraintes. |
| V1 : cartes NDVI/NDWI et estimation des besoins agricoles. | V1 : plusieurs zones, validation spatiale et variables multimodales si disponibles. | V1 : agent IA, RAG documentaire sourcé et API permettant de retrouver les chiffres. |

**Exemple de parcours utilisateur :** sélectionner Marrakech (point initial) → consulter l'historique de pluie et l'indice SPI-3 → comparer la prévision à la baseline → consulter les observations de barrages sur leurs propres dates → lancer un scénario fictif de baisse de l'offre → exporter les résultats et leurs sources. Dans la V1, demander à l'agent « Pourquoi le risque change-t-il ? » ; l'agent consulte les résultats réellement calculés et cite les preuves.

### Périmètre et objectifs

- **MVP obligatoire** : un prototype exécutable hors ligne sur les fichiers fournis, sans cloud ni clé LLM. Ingestion/qualité, EDA, SPI-3, prévision à un mois, dashboard, cinq barrages, simulation, exports, tests, documentation.
- **V1 conditionnelle** : acquisition multi-mailles et limites de bassin ; images satellitaires et WaPOR ; estimation agricole ; FastAPI/PostGIS ; assistant LangGraph + RAG ; validation et recette enrichie.
- **Hors périmètre actuel** : promesse de prédiction des volumes de barrages, pilotage physique ou allocation réelle, diagnostic de sécheresse à partir d'une seule image, cartographie nationale avec une seule maille météo. Ne lancer ces extensions qu'après données, validation et décision de périmètre.

## 2. Contrat de données : ce qui existe vraiment

L'audit préalable est daté du 18 décembre 2026. Le ZIP `inputs/AquaMind_AI_Datasets_Verifies.zip` doit être conservé intact. Codex doit vérifier lui-même les fichiers à l'import, plutôt que supposer que les chiffres de l'audit sont toujours exacts.

### Fichiers inclus

| Fichier dans le ZIP | Format / quantité auditée | Rôle |
|---|---|---|
| `nasa_marrakech_1981_2024.csv` | 16 071 dates, 1981-01-01 à 2024-12-31, T2M, PRECTOTCORR | Historique long pour la climatologie SPI. |
| `nasa_marrakech_2000_2024.csv` | 9 132 dates, 7 variables météo | Features additionnelles / étude ET0 ; recouvre la même maille du premier fichier. |
| `barrages_tensift_2026.csv` | 605 lignes, cinq barrages, 121 dates, août–nov. 2026 | Suivi réel des volumes et taux. |
| `barrages_sources/*.xlsx` | Quatre fichiers officiels | Traçabilité et vérification des tableaux originaux. |
| `sentinel_catalogue_echantillon.csv` | Trois métadonnées STAC de mai 2024 | Preuve de présence de scènes, **pas de bandes raster**. |
| `README_dataset.md` | Notice et URLs | Données, licences, limites, requêtes reproductibles. |

NASA : point latitude 31,6° N, longitude −8,0° ; réanalyse/estimation sur grille, pas une station. Dates au format YYYYMMDD, LST (local solar time documenté) ; unités T2M et T2M_MIN/MAX en °C, PRECTOTCORR en mm/j, RH2M en %, WS2M en m/s, ALLSKY_SFC_SW_DWN en MJ/m²/j. Les deux fichiers se recouvrent : joindre par date sur la période commune, contrôler les divergences, ne pas concaténer aveuglément. Aucun code −999 observé dans l'audit ; détecter tout autre manquant.

Barrages : source ABH Tensift, licence ODbL ; clé date–barrage, capacité et réserve en millions de m³, remplissage en %. Le 8 novembre 2026 est absent ; le marquer comme manquant. Les noms source restent conservés. Recalculer le taux avec une tolérance d'audit de 0,01 point de pourcentage pour les données fournies ; journaliser les écarts. Ne pas unir par date les barrages 2026 et la météo 1981–2024 comme s'il s'agissait d'observations contemporaines.

### Sources d'extension — ne pas les déclarer téléchargées

| Source | Couche / intérêt | Action avant usage |
|---|---|---|
| [CHIRPS v3](https://www.chc.ucsb.edu/data/chirps3) | Pluie 0,05°, depuis 1981 | Export mensuel sur bassin, vérifier accès ; erreur 429 observée au sous-répertoire. |
| [ERA5-Land](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-monthly-means?tab=overview) | Climat, humidité du sol | Vérifier compte/conditions, unités, périodes et délai de publication. |
| [SPEIbase](https://spei.csic.es/database.html) | SPEI-3/6, contrôle indépendant de tendance | Extraire zone ; indice différent du SPI, ne pas l'utiliser comme vérité terrain. |
| [MODIS MOD13Q1](https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1) | NDVI/EVI, qualité | Exporter les statistiques du bassin, filtrer qualité. |
| [Sentinel-2 / Copernicus](https://dataspace.copernicus.eu/) | Bandes B3/B4/B8/B11, SCL | Confirmer accès/compte et télécharger petite emprise ; tester le masque. |
| [JRC Global Surface Water](https://developers.google.com/earth-engine/datasets/catalog/JRC_GSW1_4_MonthlyHistory) | Eau historique 1984–2021 pour v1.4 | Comparaison temporelle et masque, pas volume. |
| [FAO WaPOR](https://www.fao.org/in-action/remote-sensing-for-water-productivity/wapor-data/en) | ET0, ET réelle, productivité | Choisir produit/résolution, dates, licence ; export vérifié. |
| [HydroBASINS](https://www.hydrosheds.org/products/hydrobasins) | Limites de bassins | Identifier polygones d'intérêt, valider géométrie. |
| [GloLakes](https://essd.copernicus.org/articles/16/201/2024/index.html) | Estimation satellite de volume | Vérifier présence des barrages ciblés, type et qualité ; pas un historique officiel. |

**Non disponibles/confirmés à ce stade :** séries pluriannuelles officielles de stockage, débits entrants/lâchers, prélèvements, demandes sectorielles, rendements de réseaux, cultures/parcelles et droits d'eau. Demander aux organismes compétents avant option opérationnelle. L'assistant ne devra jamais combler ces lacunes en inventant des chiffres.

Sources principales du pack : [NASA POWER](https://power.larc.nasa.gov/docs/services/api/temporal/daily/), [Open Data Maroc — Tensift](https://www.data.gov.ma/data/fr/dataset/situation-journaliere-des-barrages-dans-le-bassin-du-tensift), [Copernicus STAC](https://documentation.dataspace.copernicus.eu/APIs/STAC.html). Méthodes : [WMO SPI](https://www.droughtmanagement.info/literature/WMO_standardized_precipitation_index_user_guide_en_2012.pdf), [FAO-56 ETc](https://www.fao.org/4/x0490e/x0490e0a.htm). Voir le cahier des charges pour les sources additionnelles.

## 3. Architecture et organisation proposées

```mermaid
flowchart LR
    A[Sources réelles] --> B[Pipeline ingestion et QA]
    B --> C[(CSV / Parquet)]
    C --> D[SPI et prévision]
    C --> E[Suivi barrages]
    F[Paramètres hypothétiques] --> G[Solveur]
    D --> H[Dashboard Streamlit]
    E --> H
    G --> H
    C -. V1 .-> I[PostGIS / FastAPI]
    J[Sentinel / WaPOR] -. V1 .-> I
    I -.-> K[Agent LangGraph / RAG]
    K -.-> H
```

La mise en place de microservices, Docker et base PostgreSQL n'est pas indispensable au MVP. Développer d'abord les fonctions Python testables ; brancher Streamlit directement sur leurs sorties préparées. FastAPI, PostgreSQL/PostGIS et LangGraph viennent ensuite, pour répondre à des besoins justifiés.

**Arborescence cible proposée (à créer progressivement, pas encore présente) :**

```text
AquaMind_AI/
├── AGENTS.md
├── README.md
├── ROADMAP.md
├── PROGRESS.md
├── inputs/                         # fichiers d'origine intacts
├── configs/                        # zones, périodes, seuils, schémas, paramètres
├── data/
│   ├── raw/                        # bruts extraits, non modifiés
│   ├── interim/                    # données standardisées
│   └── processed/                  # données métier prêtes à analyser
├── src/aquamind/
│   ├── data/                       # ingestion, QA, transformations
│   ├── features/                   # SPI, variables temporelles
│   ├── models/                     # baselines, entraînement, évaluation
│   ├── scenarios/                  # solveur et contrats
│   ├── geospatial/                 # V1
│   ├── api/                        # V1
│   └── agent/                      # V1
├── app/                            # dashboard Streamlit
├── notebooks/                      # EDA exploratoire, pas logique métier unique
├── tests/                          # tests unitaires, intégration, smoke
├── artifacts/
│   ├── models/                     # modèles sérialisés + métadonnées
│   └── reports/                    # QA, métriques, prédictions, recette
├── docs/                           # référence et documentation technique
├── requirements.txt / lockfile
├── .env.example                    # sans secret, si nécessaire
└── .gitignore
```

Python 3.11/3.12 selon environnement testé ; pandas, numpy, scipy, scikit-learn, matplotlib/Plotly, Streamlit, pytest. XGBoost seulement si utile ; Folium ou Plotly pour carte. V1 : xarray/rasterio/GeoPandas, FastAPI, PostgreSQL/PostGIS, LangGraph, recherche documentaire. CPU local suffisant pour le MVP ; aucune exigence GPU. Versionner les dépendances, les configs et les résultats de référence. Exclure données volumineuses et secrets de Git ; conserver chemins d'accès et checksums.

### Interfaces et données préparées (contrats)

| Objet logique | Champs essentiels |
|---|---|
| climate_daily | grid_id, date, rain_mm, temp_c, variables additionnelles disponibles, source_id, quality_flag |
| drought_monthly | grid_id, month, rain_mm, rain_3m_mm, spi3, quality_flag, calibration_id |
| dam_observation | dam_id, date, capacity_Mm3, reserve_Mm3, fill_pct, source_file, quality_flag |
| forecast | grid_id, issue_date, target_month, horizon_months, spi3_pred, model_version, méthode/incertitude si validée, kind |
| scenario | scenario_id, période, offre_m3, demandes_m3, minima_m3, poids, allocations_m3, déficits_m3, statut, kind=simulation |
| source_registry | source_id, URL, licence, version, zone, date d'accès, période, hash, transformations |

ISO 8601 pour dates, type numérique strict et unités explicites. Préserver noms et valeurs originales. Si ajout d'un champ, en documenter l'utilisation et migration. Définir les chemins/noms exacts dans configs et README durant M00.

## 4. Règles scientifiques et UX bloquantes

**Cible de prédiction :** SPI normalisé correctement ; employer le terme SPI-3 partout. À une date d'émission t connue, prévoir `y = SPI3(t+1)` à un mois. Additionner trois mois de précipitations, ajuster une distribution par mois calendaire avec traitement des zéros sur 1981–2010 uniquement, transformer en score normal, stocker paramètres/qualité. Traiter les premiers mois incomplets, les mois manquants et distributions instables ; ne pas masquer une anomalie par extrapolation. La calibration initiale doit être reproductible ; les comparaisons finales se font après la période de référence.

**Splits par mois cible** : train 2011–2018 ; validation 2019–2021 ; test 2022–2024. Features à t ou antérieures, selon date de disponibilité ; inclure retards SPI/pluie, cumuls, anomalies et saisonnalité. Les transformations de ML sont ajustées sur train uniquement pour sélection ; test final scellé avant réglage, après choix éventuel refit train+validation documenté et intervalle calculé sans test. Pour chaque split, les dates des features doivent être antérieures aux dates cibles. Une seule maille = échantillon mensuel modeste (~96 cibles train avant exclusions), pas 16 071 exemples ML mensuels. Baselines : persistance SPI3(t), climatologie train par mois calendaire. Modèles candidats : Ridge, éventuellement Random Forest/XGBoost. Comparaison MAE/RMSE, matrice de confusion avec seuil SPI ≤ −1, rappel/F1 si évaluables ; signaler effectifs rares/indéfinis. Ne présenter une probabilité qu'après calibration et évaluation. Si modèle plus mauvais que baseline, sélectionner la baseline et expliquer. Rapport d'incertitude empirique si suffisant ; sinon afficher « non estimable » et expliquer, pas de faux intervalle.

**Barrages** : statistiques historiques en Mm³ et %, affichage « observé août–novembre 2026 ». Pas de prédiction robuste de réserves avec 4 mois. Ne pas utiliser SPI comme conversion directe en stockage.

**Optimisation** : S offre et Dᵢ demandes hypothétiques en m³ sur la même période ; xᵢ allocation, uᵢ = Dᵢ − xᵢ ; minimiser somme(wᵢ × uᵢ), sous 0 ≤ xᵢ ≤ Dᵢ, somme(xᵢ) ≤ S, xᵢ ≥ minima Lᵢ si faisable. Comparer une référence proportionnelle faisable (respect des mêmes minima, allouer d'abord ceux-ci, puis le résiduel au prorata des demandes résiduelles) à la solution pondérée ; gérer l'offre excédentaire et les entrées nulles. Paramètres et pondérations doivent être explicites, non normatifs. Si S < somme(Lᵢ) ou Lᵢ > Dᵢ, renvoyer infaisabilité. Aucune allocation automatique réelle. Les contraintes réseau/pertes ne seront ajoutées qu'avec données adéquates.

**Interface** : distinguer observation, indice calculé, prévision, estimation satellite et scénario fictif par libellés/couleurs, date de fraîcheur, unités, source, qualité. Le dashboard MVP peut afficher un marqueur météo au point connu et les barrages si leurs coordonnées sont vérifiées (sinon une table), pas une carte de risque fine extrapolée à tout le bassin.

## 5. Étapes de développement

Chaque tâche a un ID stable. Les critères sont bloquants pour la validation. Les chemins sont cibles proposées, adaptables en M00 par décision documentée. Les preuves (logs, rapports, tests) doivent être consignées dans PROGRESS.md. Les durées sont indicatives, pas des résultats acquis.


### M00 — Initialisation, contrats et reproductibilité

**Périmètre :** MVP. **Dépendances :** Aucune.

**M00-01 — Inspecter le dépôt et les entrées**

- Travail : Inspecter fichiers existants, Git et archive, checksum, droits et Python ; noter les écarts avec l'audit.
- Validation : Inventaire dans PROGRESS et registre d'entrée ; archive lisible si fournie, fichiers attendus et tailles vérifiés ; aucun fichier source écrasé. Adaptation du 18/12/2026 : seuls les neuf fichiers déjà décompressés sont présents. Contrôler leurs SHA-256 et l'intégrité des conteneurs XLSX ; ne pas prétendre vérifier le ZIP d'origine absent. Extraction M01-01 remplacée par copie vérifiée des entrées fournies si le ZIP reste absent.

**M00-02 — Installer l'environnement minimal**

- Travail : Créer venv, packaging, requirements/lockfile, .gitignore, config des chemins et des zones. Installer uniquement les dépendances MVP.
- Validation : Commande d'installation reproductible ; import aquamind, test smoke pytest succès ; versions réellement installées consignées.

**M00-03 — Fixer les contrats et la structure**

- Travail : Créer modules vides strictement nécessaires, conventions des dates/unités, identifiants et schémas ; config des périodes SPI/ML.
- Validation : README avec commandes et structure ; config validée ; premier test de contrat ; données brutes préservées.

**M00-04 — Valider le jalon initial**

- Travail : Établir commandes de vérification et mécanisme de logs ; vérifier le registre des tâches et le premier lancement.
- Validation : M00-01..03 validées, pas de blocage critique, état du dépôt et prochaine action documentés.

**Jalon M00 :** Projet initial utilisable, données intactes, commande de test documentée.

### M01 — Acquisition, pipeline ETL et EDA

**Périmètre :** MVP. **Dépendances :** M00.

**M01-01 — Extraire et inventorier les données**

- Travail : Extraire le ZIP dans data/raw sans modifier les originaux ; ajouter contrôles SHA-256, licence, provenance, noms et dates au registre.
- Validation : Manifest produit ; données NASAs et quatre XLSX/CSV barrages lus ; compteurs vérifiés par rapport à 16 071, 9 132, 605 et 3 métadonnées ; écart éventuel expliqué.

**M01-02 — Normaliser météo**

- Travail : Convertir dates NASA, valeurs numériques et unités ; comparer chevauchement pluie/température sur 2000–2024 ; gérer −999, trous, doublons, valeurs suspectes.
- Validation : climate_daily unique par grid_id/date, aucun recouvrement dupliqué, écart entre sources signalé ; tests de conversion et valeurs manquantes.

**M01-03 — Normaliser et contrôler barrages**

- Travail : Vérifier le CSV long contre originaux si nécessaire ; attribuer dam_id stable ; contrôle capacité, réserve et taux ; inspecter dates manquantes.
- Validation : dam_observation, cinq barrages et 121 dates attendues, absence du 8 nov. visible ; taux cohérent selon tolérance, aucune imputation silencieuse.

**M01-04 — Produire EDA et contrôles qualité**

- Travail : Agrégation météo mensuelle complète, sommes pluie, moyennes température, couverture ; graphiques saisonniers, séries barrages, matrice des manquants et résumé.
- Validation : Rapport QA et EDA avec nombres réels, périodes distinctes et sources ; export préparé reproductible ; test d'agrégation et de mois incomplet.

**Jalon M01 :** Jeux météo et barrage préparés, rapport QA et EDA reproductibles.

### M02 — Construction de l'indicateur SPI-3

**Périmètre :** MVP. **Dépendances :** M01.

**M02-01 — Implémenter SPI-3**

- Travail : Calcul cumuls sur trois mois, ajustement par mois calendaire gamma + masse à zéro sur 1981–2010, transformation normale bornée numériquement et gestion des cas dégénérés.
- Validation : Fonction pure et testable ; params de calibration/version conservés, absence de mois incomplets propagée ; résultats finis sur cas admissibles.

**M02-02 — Valider la climatologie**

- Travail : Contrôler effectifs d'ajustement, cohérence des distributions, histogrammes et périodes humides/sèches ; comparer à une référence indépendante si disponible.
- Validation : Rapport de validation avec effectifs par mois/diagnostics ; SPI mesuré uniquement sur pluie, limites et anomalies expliquées. Pas de validation externe prétendue si absente.

**M02-03 — Générer la table mensuelle**

- Travail : Créer drought_monthly avec date, pluie mensuelle, cumul, SPI, qualité, calibration ; construire classes de sécheresse avec seuil documenté et feuille de métadonnées.
- Validation : CSV/Parquet versionné, valeurs et labels testés ; aucun NaN masqué ni valeur du futur dans la référence.

**M02-04 — Tester et figer**

- Travail : Tests de rolling, trous, mois incomplets, valeur de référence, invariance après ajout de dates futures (climatologie figée).
- Validation : Rapport et résultats pytest archivés ; produit prêt à servir de cible ML.

**Jalon M02 :** Indice calculé de façon reproductible, calibration figée et tests.

### M03 — Prévisions, évaluation et artefacts ML

**Périmètre :** MVP. **Dépendances :** M02.

**M03-01 — Créer dataset supervisé**

- Travail : Créer features disponibles à la date t et cible SPI3(t+1), retards pluie/SPI, saison; splits temporels par mois cible selon section 4.
- Validation : Rapport tailles/intervalle de chaque split ; tests d'absence de leakage, dates features ≤ date émission < cible ; test final figé.

Clarification approuvée par l'utilisateur le 19/12/2026 : les dates réelles de publication NASA étant inconnues, M03-01 prépare un backtest rétrospectif avec `nominal_issue_date` théorique en fin de mois et `actual_issue_date` inconnue. Le contrôle temporel porte sur la coupure nominale ; aucune disponibilité opérationnelle ni émission historique réelle n'est revendiquée. Le contrat des prévisions opérationnelles reste conditionné à une disponibilité réellement établie.

**M03-02 — Entraîner baselines et candidats**

- Travail : Implémenter persistance et climatologie train ; Ridge puis candidat si justifié ; ajuster imputations/scalers sur train, régler sur validation seulement.
- Validation : Runs reproductibles, seeds/configs enregistrés, métriques validation et comparatif même dates ; pas de test utilisé pour choix de modèle.

**M03-03 — Évaluer le modèle retenu**

- Travail : Évaluer une fois sur test final ; MAE/RMSE, rappel/F1 et confusion avec seuil, erreurs saisonnières et effectifs ; intervalle ou incertitude documentée.
- Validation : Rapport test réel, baseline et ML ; si moins bon, conserver baseline ; aucun chiffre inventé, limitations petit échantillon documentées.

**M03-04 — Écrire interface de prédiction**

- Travail : Sauver modèle ou baseline, version, features, période, date d'émission, règles et prédictions de test ; fonction predict validant entrées et cas indisponibles.
- Validation : Artefact relisible, même prédiction à config identique, table forecast, test d'inférence, échec explicite avec données manquantes. Afficher dernière date disponible, pas faux live.

Clarification M03-04 du 19/12/2026 : conformément au backtest approuvé et à la demande sans réentraînement, sérialiser les paramètres déjà archivés, vérifier leur équivalence sur validation et copier les prédictions test existantes. Première table forecast en variante explicitement rétrospective : issue_date réelle inconnue, nominal_issue_date théorique, qualité post-hoc et fraîcheur visibles. Pas de nouvelle évaluation ni optimisation sur test, pas de prévision opérationnelle revendiquée.

**Jalon M03 :** Comparaison hors échantillon honnête et modèle final ou baseline versionnée.

### M04 — Dashboard de suivi et prévision

**Périmètre :** MVP. **Dépendances :** M01, M02, M03.

**M04-01 — Construire la vue d'ensemble**

- Travail : Créer Streamlit avec choix de date/zone disponible, tuiles de provenance et fraîcheur, indicateurs météo calculés et zones de données.
- Validation : Lancement local documenté ; aucune couverture extrapolée ; sources et date visibles.

**M04-02 — Vue sécheresse**

- Travail : Afficher pluie/ SPI historique et prévisions/backtests distingués, seuil, modèle/baseline, métriques et limites.
- Validation : Graphiques appariés aux fichiers préparés ; test de cohérence CSV/interface et date de coupure.

**M04-03 — Vue barrages**

- Travail : Afficher table et courbes par barrage, réserve Mm³, capacité et remplissage %, manque du 8 nov. marqué ; coordonnées cartographiques seulement vérifiées.
- Validation : Cinq barrages sélectionnables, aucun chiffre futur inventé ; unités et provenance cohérentes.

**M04-04 — Qualité, carte et export**

- Travail : Carte du point météo (et autres points justifiés), filtres, erreurs/états vides, export CSV observation/prévision avec sources.
- Validation : Smoke test Streamlit ou test d'interface reproductible, export conforme et validation visuelle des pages ; aucune fausse haute résolution.

**Jalon M04 :** Interface affichant sources, séries, prévisions et barrages avec statuts corrects.

### M05 — Simulateur d'allocation

**Périmètre :** MVP. **Dépendances :** M01 (contrats), M04 (intégration).

**M05-01 — Spécifier et valider les entrées**

- Travail : Schéma offre, période, demandes, minima, poids non négatifs, unités ; distinguer hypothèses et observations.
- Validation : Tests de validation : volumes négatifs, minima > demande, poids, offre zéro, totaux ; erreurs lisibles.

**M05-02 — Implémenter référence et solveur**

- Travail : Répartition résiduelle proportionnelle après minima, scipy linprog/OR-Tools pour minimiser déficit pondéré ; inspecter statut d'infaisabilité.
- Validation : Tests de solution faisable, contraintes, somme allocations ≤ offre, minima, limite offre excédentaire, infaisabilité et comparaison à référence.

**M05-03 — Créer écran de scénarios**

- Travail : Formulaires, tableau comparatif, déficit total et pondéré, paramètres et avertissement SCÉNARIO FICTIF ; aucune modification de données brutes.
- Validation : Interface appelle les fonctions testées ; résultat recalculable via mêmes entrées ; cas infaisable sans décision cachée.

**M05-04 — Exporter et valider**

- Travail : Export CSV/JSON contenant tous paramètres, résultat, statut et unités ; test intégration dashboard et solveur.
- Validation : Démonstration sur scénario fictif de 100 000 m³ d'offre / 125 000 m³ de demande ; déficit incompressible ≥25 000 m³ ; contraintes vérifiées.

**Jalon M05 :** Solveur local, scénarios comparables, aucune confusion entre réel et fictif.

### M06 — Recette et livraison du MVP

**Périmètre :** MVP. **Dépendances :** M00–M05.

**M06-01 — Recette reproductible**

- Travail : Installer dans environnement propre si possible, exécuter ingestion/QA, SPI, modèle/évaluation, dashboard et simulateur ; test sans API réseau.
- Validation : Commandes exactes, logs, statut et temps observé ; tests de données absentes et panne locale ; erreurs résolues ou bloqueurs déclarés.

**M06-02 — Auditer qualité scientifique**

- Travail : Contrôler splits, provenance, baseline, incertitude, dates et séparation réel/simulation, licences et absence de secrets.
- Validation : Checklist de recette signée par preuves ; no-go si leakage, données fabriquées ou métriques non supportées.

**M06-03 — Finaliser documentation et démo**

- Travail : README installation/lancement, guide utilisateur, rapports QA/EDA/ML, captures réelles si app lancée, script pitch 3–5 min.
- Validation : Un tiers peut relancer le projet à partir du dossier ; limites, données manquantes et résultats véritables sont visibles.

**M06-04 — Clore MVP et planifier V1**

- Travail : Vérifier toutes les tâches M00–M06, dresser limitations et améliorations de V1, sauvegarder état/livrables.
- Validation : MVP validé seulement si toutes tâches/critères remplis ; registre complet et V1 encore à faire ou bloquée.

**Jalon M06 :** Prototype exécutable et dossier scientifique honnête.

### V07 — Extension spatiale et acquisition multi-maille

**Périmètre :** V1. **Dépendances :** M06.

**V07-01 — Choisir emprise et mailles**

- Travail : Obtenir limites HydroBASINS, vérifier périmètre Tensift, choisir 5–20 mailles justifiées selon résolution, enregistrer zones et qualité géométrique.
- Validation : GeoJSON versionné, coordonnées/sources et contrôle CRS ; vérifier que les points couvrent la zone, pas de fausse précision.

**V07-02 — Acquérir séries climatiques**

- Travail : Étendre NASA/CHIRPS avec API/exports légitimes ; tester un extrait, respecter quotas ; normaliser unités/dates/délais.
- Validation : Au moins les zones réellement acquises sont identifiées ; manifest, QA, erreurs et cache ; si accès bloqué, statut BLOQUE sans données factices.

**V07-03 — Élargir modèle et validation**

- Travail : Calcul SPI par maille avec calibration indépendante ; reproduire splits temporels et évaluer zones tenues à l'écart ; comparer météo seule / multimodale si variables accessibles.
- Validation : Métriques spatiales et temporelles, critères identiques aux baselines ; carte et incertitude par résolution réelle.

**V07-04 — Intégrer cartes multi-zones**

- Travail : Carte de zones/mailles réellement couvertes, légende, date, filtre, validation comparaison avec exports.
- Validation : Carte correcte sans interpolation trompeuse, tests des géométries et cohérence avec forecasts et données.

**Jalon V07 :** Données multi-zones et validation spatiale, pas couverture inventée.

### V08 — Télédétection et besoins agricoles

**Périmètre :** V1. **Dépendances :** M06, V07 (géométries), accès données.

**V08-01 — Acquérir les rasters**

- Travail : Exporter une petite emprise Sentinel-2 L2A avec B3/B4/B8/B11/SCL ; contrôler licence, CRS, résolution, période et pixel valide ; WaPOR ET0 si accessible.
- Validation : Un vrai raster lu et affichable, métadonnées enregistrées, couverture valide contrôlée ; si aucun accès, BLOQUE.

**V08-02 — Calculer indices et surface d'eau**

- Travail : Masque SCL nuages/ombres/neige, NDVI=(B8−B4)/(B8+B4), NDWI=(B3−B8)/(B3+B8), MNDWI optionnel ; aire eau par pixels valides, comparer périodes/contrôle JRC.
- Validation : Tests dénominateur nul, qualité, CRS, unités ; rapport couvrant différences et limites ; pas de conversion surface→volume.

**V08-03 — Estimer besoin agricole**

- Travail : FAO-56 ETc=Kc×ET0 ; net=max(0,ETc−Peff) ; brut_m3=net_mm×ha×10/efficacité. Tester rendement 0<η≤1, période et hypothèses.
- Validation : Estimation vérifiée arithmétiquement ; surfaces et Kc locaux ou hypothétiques explicites ; pas de recommandation opérationnelle.

**V08-04 — Intégrer la vue télédétection**

- Travail : Comparer deux dates, masquer zones non valides, afficher résolution/dates/source/qualité et formulaire agricole ; exporter résultats.
- Validation : Test UI, qualité renseignée et informations manquantes signalées ; seuil initial de couverture valide 70% à calibrer.

**Jalon V08 :** Indices et estimations agronomiques traçables ; pas de prescription.

### V09 — API, persistance et industrialisation

**Périmètre :** V1. **Dépendances :** M06 ; V07/V08 pour leurs endpoints facultatifs.

**V09-01 — Mettre en place PostgreSQL/PostGIS**

- Travail : Schéma, migrations, contraintes, index spatial/temporel ; Docker Compose si adapté ; charger données préparées.
- Validation : Environnement local démarre avec config sans secret ; migration et intégrité testées ; réinitialisation non destructive documentée.

**V09-02 — Exposer FastAPI**

- Travail : Endpoints GET /api/v1/sources, zones, indicators, dams, forecasts ; POST /api/v1/scenarios. Schémas Pydantic, erreurs, filtre dates et statut.
- Validation : OpenAPI, tests contrat/erreurs ; sorties égales aux fonctions MVP, limites absences de données.

**V09-03 — Reconnecter interface et améliorer QA**

- Travail : Faire consommer API sélectionnée, cache, logs, version des modèles, état des imports ; mesurer appels locaux.
- Validation : Tests intégration, reproduction des sorties, logs sans secret ; objectif cache <3 s sur machine documentée hors téléchargements/calcul lourd.

**V09-04 — Durcir et documenter**

- Travail : Tester sauvegarde et restauration locale, variables d'env, authentification/contrôle accès si déploiement, limites requêtes, licences et dépendances.
- Validation : Doc déploiement local reproductible, tests sécurité de base, pas d'action externe non demandée.

**Jalon V09 :** API stable et données versionnées, sans complexité inutile.

### V10 — Assistant IA et RAG documentaire

**Périmètre :** V1. **Dépendances :** M06, V09, accès LLM si nécessaire.

**V10-01 — Préparer corpus documentaire**

- Travail : Collecter manuels WMO/FAO et notices autorisées ; découpage, index simple BM25 ou embeddings justifiés, métadonnées source/titre/date/lien.
- Validation : RAG récupère passages avec références ; corpus manifest/licences ; tests requêtes pertinentes et absence de source.

**V10-02 — Définir outils contrôlés**

- Travail : get_zone_status, get_forecast, run_scenario, retrieve_documents ; valider leurs schémas et résultats ; pas de calcul numérique confié au LLM.
- Validation : Tests outils contre API et scénarios, erreurs/abstention, aucune exécution arbitraire ni action physique.

**V10-03 — Orchestrer LangGraph**

- Travail : Intention → validation → outil(s) → contrôle cohérence → synthèse sourcée ; choix modèle local ou API autorisée, mode déterministe si absence de LLM.
- Validation : Graphe et tests déterministes ; si LLM indisponible, mode repli clairement identifié (pas prétendre avoir validé le LLM).

**V10-04 — Évaluer l'assistant**

- Travail : Questions de données, prévision, hypothèses, demandes impossibles, citations et contenu documentaire hostile ; vérifier chiffres avec sorties structurées.
- Validation : Rapport d'évaluation avec réponses réelles ; sources et dates correctes, abstention et injection documentaire testées ; POST /api/v1/chat si agent validé.

**Jalon V10 :** Agent qui explique les chiffres vérifiables et s'abstient en cas de données manquantes.

### V11 — Recette complète V1

**Périmètre :** V1. **Dépendances :** V07–V10.

**V11-01 — Intégration de bout en bout**

- Travail : Tester ingestion multi-zones, prévision, carte satellite, besoins, solveur, API, agent et exports sur données réellement disponibles.
- Validation : Tests end-to-end et journal d'exécution ; fonctions indisponibles identifiées, pas de contournement.

**V11-02 — Audit final et documentation**

- Travail : Contrôler science, qualité, données, contraintes, sécurité, frais éventuels et licences ; guide d'installation et de démo complet.
- Validation : Liste des fonctionnalités validées avec preuves ; architecture et versions à jour ; aucune promesse non vérifiée.

**V11-03 — Clore la version**

- Travail : Calculer progression réelle, consigner limites et backlog distinct notamment réserves de barrage conditionnelles.
- Validation : V1 déclarée complète uniquement si toutes V07–V11 validées ; sinon livrer périmètre partiel documenté.

**Jalon V11 :** Version intégrée, reproductible et limitations assumées.

## 6. Cadence de réalisation et règles de progression

Proposition hackathon : M00–M01 H0–H6 ; M02–M03 H6–H16 ; M04 H16–H26 ; M05 H26–H36 ; M06 H36–H48. Hypothèse : environnement et fichiers accessibles, équipe capable de développer dans ce délai. Si temps insuffisant, livrer la meilleure version validée, pas une simulation présentée comme produit abouti.

Version complète : prévoir environ six semaines (estimation non contractuelle, acquisition et comptes pouvant rallonger le planning). Semaine 1 : setup et acquisition ; S2 : ETL/SPI ; S3 : modèle, évaluation et dashboard ; S4 : scénario et télédétection ; S5 : API et agent ; S6 : recette et documentation. Les dépendances de phases priment sur les dates. Les extensions bloquées par des données sont indépendamment signalées ; aucun saut silencieux.

### Comment mesurer l'avancement

- Compter uniquement les tâches VALIDEES, sur une base stable : pourcentage MVP = tâches MVP validées / total MVP × 100 ; pourcentage V1 = tâches V1 validées / total V1 × 100.
- Le pourcentage est **un indicateur de tâches terminées**, pas une estimation d'effort, ni un score de performance du modèle.
- Tâche : A_FAIRE, EN_COURS, BLOQUE, NON_TESTE, VALIDE. Si critères incomplets : ne pas marquer VALIDE.
- Jalon : GO si toutes les tâches de la phase et ses dépendances sont validées ; NO GO si un défaut bloquant demeure ; NON_ATTEINT sinon.
- Toute preuve doit référencer un chemin réel, une commande exécutée, un résultat ou un rapport ; chaque session est datée et suivie d'une prochaine action.
- Si une tâche change ou est ajoutée, documenter la modification du périmètre et du dénominateur. Si réouverte, le compteur diminue.
- Ne pas recopier les mêmes informations dans plusieurs registres contradictoires : ROADMAP.md décrit le plan ; PROGRESS.md fait foi sur l'état réel, sous réserve de contrôle Git/tests/fichiers.

## 7. Definition of Done globale

Le MVP est validé uniquement si : données et sources traçables ; EDA et SPI reproductibles ; modèle sélectionné sans fuite temporelle, baseline comparée honnêtement ; dashboard exécutable ; 5 barrages visualisés avec dates véritables ; solveur faisable ou infaisabilité explicite ; exports vérifiables ; tests et README exécutables ; aucune fausse précision, aucun secret ni frais imposé. Une V1 non achevée ne bloque pas un MVP valide, mais une fonctionnalité non réalisée ne doit jamais être annoncée.

Le projet est initialement en phase M00. L'audit externe et le cahier des charges ont été produits, **aucune implémentation, aucun modèle entraîné et aucune recette de code n'ont encore été effectués dans ce dossier**.
