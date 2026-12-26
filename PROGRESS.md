# AquaMind AI — Registre d'avancement

**Initialisation : 18/12/2026.** À maintenir par Codex à chaque tâche ; ne pas effacer les historiques. Il s'agit de l'état du développement **dans ce dossier** : l'audit préalable a été réalisé, mais toutes les tâches d'implémentation et de validation restent à faire.

## Synthèse actuelle

| Indicateur | État actuel |
|---|---|
| Phase active | Aucune — V1 validée par l'utilisateur le 26/12/2026 |
| Tâche active | Aucune |
| MVP — tâches validées | 28 / 28 (100 %), MVP validé le 22/12/2026 |
| V1 — tâches validées | 19 / 19 (100 %) |
| Dernier jalon validé | M06 : GO, approuvé par l'utilisateur le 22/12/2026 |
| Dernière vérification du code | 26/12/2026 : reconstruction 16 étapes PASS ; 182 tests réussis, 5 ignorés ; 187 avec la base avant correction |
| Dernière publication | a528b485000f3f552c3b0020ba7d21f834df8aba (V11) ; test GitHub Actions n° 8 réussi |
| Prochaine action | Choix d'une licence et préparation de la soutenance (hors roadmap) |

Statuts tâches : A_FAIRE · EN_COURS · BLOQUE · NON_TESTE · VALIDE. Statuts jalons : NON_ATTEINT · GO · NO_GO. **Pas de VALIDE sans preuve.** Pourcentages par comptage de tâches (pas pourcentage de temps). Actualiser la synthèse après chaque changement de statut.

## Éléments acquis avant le développement

| Élément | Preuve / limitation |
|---|---|
| Cahier des charges | docs/reference/Cahier_des_charges.pdf ; 11 pages |
| Audit météo NASA | inputs/ archive : historique 1981–2024 (16 071 dates) et 2000–2024 (9 132 dates), une maille proche de Marrakech, à contrôler en M00/M01 |
| Audit barrages | Pack : 4 XLSX officiels, CSV 605 lignes ; 5 barrages, 121 dates en 2026, 8 novembre absent |
| Sentinel-2 | Pack : 3 métadonnées de scènes, aucune bande raster |
| Autres couches | Catalogues seulement confirmés ; téléchargement/extraction non vérifiés |
| Code, modèles, dashboard et tests | État actuel : voir la synthèse et les rapports docs/*_checks.md |

## Jalons

| Phase | Objet | Statut | Dépendances | Validation / preuve |
|---|---|---|---|---|
| M00 | Initialisation, contrats et reproductibilité | GO | Aucune | docs/m00_04_checks.md ; 4/4 tâches ; validation utilisateur explicite le 18/12/2026 |
| M01 | Acquisition, pipeline ETL et EDA | GO | M00 | docs/m01_04_checks.md ; 4/4 tâches ; validation et publication confirmées par l'utilisateur le 18/12/2026 |
| M02 | Construction de l'indicateur SPI-3 | GO | M01 | 4/4 tâches ; docs/m02_04_checks.md et manifeste M02-SPI3-v1 ; clôture approuvée avec réserves par l'utilisateur |
| M03 | Prévisions, évaluation et artefacts ML | GO | M02 | 4/4 tâches techniques ; docs/m03_04_checks.md, modèle JSON et manifeste ; réserves scientifiques ; clôture et publication confirmées par l'utilisateur le 22/12/2026 |
| M04 | Dashboard de suivi et prévision | GO | M01, M02, M03 | 4/4 tâches ; docs/m04_checks.md ; clôture et publication confirmées par l'utilisateur le 22/12/2026 |
| M05 | Simulateur d'allocation | GO | M01 (contrats), M04 (intégration) | 4/4 tâches ; docs/m05_checks.md ; publication confirmée par l'utilisateur le 22/12/2026 |
| M06 | Recette et livraison du MVP | GO | M00–M05 | 4/4 tâches ; docs/m06_checks.md ; validé par l'utilisateur le 22/12/2026 |
| V07 | Extension spatiale et acquisition multi-maille | GO | M06 | 4/4 tâches ; docs/v07_04_checks.md ; validée par l'utilisateur le 25/12/2026 |
| V08 | Télédétection et besoins agricoles | GO | M06, V07 (géométries), accès données | 4/4 tâches ; docs/v08_checks.md ; validé par l'utilisateur le 26/12/2026 |
| V09 | API, persistance et industrialisation | GO | M06 ; V07/V08 pour leurs endpoints facultatifs | 4/4 tâches ; docs/v09_04_checks.md ; validée par l'utilisateur le 26/12/2026 |
| V10 | Assistant IA et RAG documentaire | GO | M06, V09, accès LLM si nécessaire | 4/4 tâches ; docs/v10_checks.md ; sans LLM ; validée par l'utilisateur le 26/12/2026 |
| V11 | Recette complète V1 | GO | V07–V10 | 3/3 tâches ; docs/v11_checks.md ; validé par l'utilisateur le 26/12/2026 |

## Registre des tâches

Mettre à jour statut, preuve et date après chaque tâche. Les critères complets sont dans ROADMAP.md, par ID.

### M00 — Initialisation, contrats et reproductibilité

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M00-01 | Inspecter le dépôt et les entrées | VALIDE | scripts/inspect_inputs.py ; docs/input_inventory.json ; 9 fichiers ; critère adapté au ZIP absent | 18/12/2026 |
| M00-02 | Installer l'environnement minimal | VALIDE | docs/m00_02_checks.md ; revalidée en M00-04 après correction .gitignore /data/ ; package inclus, données exclues | 18/12/2026 |
| M00-03 | Fixer les contrats et la structure | VALIDE | docs/data_contracts.md ; docs/m00_03_checks.md ; config PASS ; pytest 11 passed ; 9 sources inchangées | 18/12/2026 |
| M00-04 | Valider le jalon initial | VALIDE | docs/m00_04_checks.md ; scripts/verify_project.py PASS et log JSON ; commit/push préparés uniquement | 18/12/2026 |

### M01 — Acquisition, pipeline ETL et EDA

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M01-01 | Extraire et inventorier les données | VALIDE | docs/m01_01_checks.md ; data/raw/manifest.json ; data/interim/source_registry.csv ; 9 copies conformes ; 3 tests réussis | 18/12/2026 |
| M01-02 | Normaliser météo | VALIDE | docs/m01_02_checks.md ; data/interim/climate_daily.csv ; artifacts/reports/weather_normalization.json ; 16 tests réussis | 18/12/2026 |
| M01-03 | Normaliser et contrôler barrages | VALIDE | docs/m01_03_checks.md ; data/interim/dam_observation.csv ; artifacts/reports/dam_normalization.json ; 20 tests réussis | 18/12/2026 |
| M01-04 | Produire EDA et contrôles qualité | VALIDE | docs/m01_04_checks.md ; 528 mois complets ; notebook 10 cellules exécutées ; 9 tests ciblés réussis | 18/12/2026 |

### M02 — Construction de l'indicateur SPI-3

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M02-01 | Implémenter SPI-3 | VALIDE | docs/m02_01_checks.md ; artifacts/reports/spi3/calibration.json ; 526 scores finis, 2 manquants attendus ; 10 tests réussis | 18/12/2026 |
| M02-02 | Valider la climatologie | VALIDE | docs/m02_02_checks.md ; artifacts/reports/spi3/validation/ ; 12 diagnostics/4 figures ; extrêmes tracés, réserves sur les queues ; 3 tests réussis | 18/12/2026 |
| M02-03 | Générer la table mensuelle | VALIDE | docs/m02_03_checks.md ; drought_monthly.csv + metadata JSON ; 528 mois, 526 SPI, 7 classes, 35 confirmations requises ; 4 tests réussis | 18/12/2026 |
| M02-04 | Tester et figer | VALIDE | docs/m02_04_checks.md ; docs/m02_freeze_manifest.json ; CSV identique, stabilité/futur/manquants PASS ; 4 cas pytest en 2,28 s ; 119 suspectes expliquées | 18/12/2026 |

### M03 — Prévisions, évaluation et artefacts ML

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M03-01 | Créer dataset supervisé | VALIDE | docs/m03_01_checks.md ; manifeste dataset/test ; 10 features, cible t+1, 96/36/36 exemples ; disponibilité réelle inconnue ; 5 tests réussis | 19/12/2026 |
| M03-02 | Entraîner baselines et candidats | VALIDE | docs/m03_02_checks.md ; docs/m03_02_selection.json ; persistance/climatologie/3 Ridge ; MAE validation 0,724211 vs 0,979824 persistance ; 5 tests réussis | 19/12/2026 |
| M03-03 | Évaluer le modèle retenu | VALIDE | docs/m03_03_checks.md ; résultat/reçu versionné ; test Ridge MAE 0,644916 vs persistance 0,964570 ; rappel 2/8, réserves ; 5 tests réussis | 19/12/2026 |
| M03-04 | Écrire interface de prédiction | VALIDE | docs/m03_04_checks.md ; configs/frozen_model.json ; forecast 36 lignes ; équivalence validation 0.0 ; 5 tests réussis ; aucun fit ni nouvelle évaluation test | 19/12/2026 |

### M04 — Dashboard de suivi et prévision

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M04-01 | Construire la vue d'ensemble | VALIDE | docs/m04_checks.md ; tests/test_dashboard.py ; indicateurs égaux aux CSV, sources et dates visibles | 22/12/2026 |
| M04-02 | Vue sécheresse | VALIDE | docs/m04_checks.md ; tests/test_dashboard.py ; courbes égales aux CSV, coupure contrôlée, incertitude non estimable affichée | 22/12/2026 |
| M04-03 | Vue barrages | VALIDE | docs/m04_checks.md ; tests/test_dashboard.py ; cinq barrages sélectionnables, 8 novembre 2026 vide et signalé | 22/12/2026 |
| M04-04 | Qualité, carte et export | VALIDE | docs/m04_checks.md ; tests/test_dashboard.py ; trois exports relus et comparés, écrans vérifiés visuellement | 22/12/2026 |

### M05 — Simulateur d'allocation

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M05-01 | Spécifier et valider les entrées | VALIDE | docs/m05_checks.md ; tests/test_scenario_inputs.py ; erreurs lisibles | 22/12/2026 |
| M05-02 | Implémenter référence et solveur | VALIDE | docs/m05_checks.md ; tests/test_solver.py ; contraintes et optimum contrôlés | 22/12/2026 |
| M05-03 | Créer écran de scénarios | VALIDE | docs/m05_checks.md ; tests/test_scenario_app.py ; contrôle visuel | 22/12/2026 |
| M05-04 | Exporter et valider | VALIDE | docs/m05_checks.md ; démo fictive 100 000 / 125 000 m³, déficit 25 000 m³ | 22/12/2026 |

### M06 — Recette et livraison du MVP

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M06-01 | Recette reproductible | VALIDE | docs/m06_checks.md ; scripts/rebuild_all.py ; installation vierge, 110 tests | 22/12/2026 |
| M06-02 | Auditer qualité scientifique | VALIDE | docs/m06_checks.md ; splits, secrets, provenance ; écarts de licence consignés | 22/12/2026 |
| M06-03 | Finaliser documentation et démo | VALIDE | README.md, docs/user_guide.md, docs/pitch.md, docs/screenshots/ ; réserve : non rejoué par un tiers | 22/12/2026 |
| M06-04 | Clore MVP et planifier V1 | VALIDE | docs/m06_checks.md, docs/v1_plan.md | 22/12/2026 |

### V07 — Extension spatiale et acquisition multi-maille

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V07-01 | Choisir emprise et mailles | VALIDE | docs/v07_01_checks.md ; configs/grid_zones.geojson ; 9 mailles ; 113 tests réussis | 25/12/2026 |
| V07-02 | Acquérir séries climatiques | VALIDE | docs/v07_02_checks.md ; docs/v07_02_manifest.json ; 9 mailles × 16 071 jours ; 116 tests réussis | 25/12/2026 |
| V07-03 | Élargir modèle et validation | VALIDE | docs/v07_03_checks.md ; docs/v07_03_results.json ; 9 mailles, maille exclue testée ; 118 tests réussis | 25/12/2026 |
| V07-04 | Intégrer cartes multi-zones | VALIDE | docs/v07_04_checks.md ; tests/test_zones_view.py ; 121 tests ; contrôle visuel | 25/12/2026 |

### V08 — Télédétection et besoins agricoles

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V08-01 | Acquérir les rasters | VALIDE | docs/v08_checks.md ; docs/v08_01_manifest.json ; 2 scènes réelles lues et affichées | 26/12/2026 |
| V08-02 | Calculer indices et surface d'eau | VALIDE | docs/v08_02_results.json ; tests CRS, masque, unités ; réserve : écart NDWI/MNDWI, sans JRC | 26/12/2026 |
| V08-03 | Estimer besoin agricole | VALIDE | tests/test_imagery.py ; calcul vérifié, hypothèses saisies | 26/12/2026 |
| V08-04 | Intégrer la vue télédétection | VALIDE | docs/v08_checks.md ; test d'écran et contrôle visuel | 26/12/2026 |

### V09 — API, persistance et industrialisation

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V09-01 | Mettre en place PostgreSQL/PostGIS | VALIDE | docs/v09_01_checks.md ; tests/test_db.py ; chargement rejoué sans doublon | 25/12/2026 |
| V09-02 | Exposer FastAPI | VALIDE | docs/v09_02_checks.md ; tests/test_api.py ; 132 tests ; essai local | 25/12/2026 |
| V09-03 | Reconnecter interface et améliorer QA | VALIDE | docs/v09_03_checks.md ; scripts/measure_api.py ; fichiers et base identiques | 25/12/2026 |
| V09-04 | Durcir et documenter | VALIDE | docs/v09_04_checks.md ; docs/local_deployment.md ; tests/test_security.py ; restauration vérifiée | 26/12/2026 |

### V10 — Assistant IA et RAG documentaire

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V10-01 | Préparer corpus documentaire | VALIDE | docs/v10_checks.md ; corpus avec guide OMM ; réserve : pas de manuel FAO | 26/12/2026 |
| V10-02 | Définir outils contrôlés | VALIDE | docs/v10_checks.md ; tests/test_agent_tools.py ; 157 tests | 26/12/2026 |
| V10-03 | Orchestrer LangGraph | VALIDE | docs/v10_checks.md ; graphe LangGraph, mode déterministe sans LLM | 26/12/2026 |
| V10-04 | Évaluer l'assistant | VALIDE | docs/v10_04_results.json ; 14/15, réserves sur l'utilité des réponses | 26/12/2026 |

### V11 — Recette complète V1

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V11-01 | Intégration de bout en bout | VALIDE | docs/v11_checks.md ; reconstruction, base, API, assistant, satellite, écrans | 26/12/2026 |
| V11-02 | Audit final et documentation | VALIDE | docs/v11_checks.md ; audit avec réserves (sans licence ni scan de vulnérabilités) | 26/12/2026 |
| V11-03 | Clore la version | VALIDE | docs/v11_checks.md ; GitHub Actions n° 8 réussi sur a528b48 | 26/12/2026 |

## Blocages, risques et conditions de décision

| ID | Sujet | Impact | État / action |
|---|---|---|---|
| R01 | Historique barrage < 4 saisons / multiannuel non confirmé | Pas de prévision fiable de réserves | Conserver suivi descriptif ; acquérir séries pluriannuelles, flux et capacité avant extension. |
| R02 | Une seule maille NASA dans pack | Pas de généralisation géographique démontrée | MVP point Marrakech ; V07 multi-mailles et validation spatiale. |
| R03 | Sentinel : métadonnées seulement | Télédétection indisponible au démarrage | Vérifier droits/quota et exporter petite zone en V08. |
| R04 | Demandes, prélèvements, règles et pertes réelles indisponibles | Optimisation opérationnelle non justifiée | Limiter M05 à scénarios explicitement fictifs. |
| R05 | SPI mensuel, petit échantillon train | Risque de surapprentissage / rareté sécheresse | Baselines, modèles simples, split temporel, rapport des effectifs. |
| R06 | Choix LLM et accès non définis | V10 potentiellement bloquée | Mode déterministe ; confirmer coût/accès éventuels avant appel payant. |
| R07 | Anciennes restrictions Git/réseau de l'agent | Publication M00 réglée manuellement par l'utilisateur | Commit/push réussis confirmés le 18/12/2026 ; opérations Git modificatrices toujours réservées à l'utilisateur. |

## Registre des décisions (ajouter, ne pas supprimer)

| Date | Décision | Motif / effet |
|---|---|---|
| 18/12/2026 | Pilote Tensift, point Marrakech au MVP | Données réelles disponibles, géographie limitée. |
| 18/12/2026 | Cible SPI-3(t+1), pas de volume de barrage | Historique de pluie long, séries hydriques courtes. |
| 18/12/2026 | Streamlit et calcul local ; API/PostGIS/agent en V1 | Éviter infrastructure avant validation du cœur scientifique. |
| 18/12/2026 | Simulations d'allocation étiquetées fictives | Demandes et règles réelles non confirmées. |
| 18/12/2026 | Une phase par défaut, validation avant poursuite | Pilotage étape par étape et reprise fiable entre sessions. |
| 18/12/2026 | M00-02 : huit dépendances MVP directes, lock complet et venv Python 3.11.0 | Installation isolée, Plotly seul pour les graphiques, SciPy pour distributions et solveur ; aucun ajout de service V1. |
| 18/12/2026 | M00-03 : quatre sous-packages MVP, six schémas documentés et premier validateur météo | Structure simple ; validation des autres tables avec leurs tâches métier, sans framework supplémentaire. TOML centralise chemins et périodes. |
| 18/12/2026 | M00-04 : réutiliser les 11 tests M00-03 ; lanceur de contrôles rapides et logs JSON locaux | Pas de relance redondante ; état courant vérifié (lock, configuration, intégrité). Jalon GO technique soumis à approbation. |
| 18/12/2026 | Commit/push préparés sans exécution ; données et PDF de référence exclus de publication | Instruction utilisateur explicite ; droits PDF non établis. Distant fourni mais restrictions locales/réseau ; M01 reste non commencée. |
| 18/12/2026 | Toutes les opérations Git modificatrices et GitHub sont désormais réservées à l'utilisateur | Remplace les anciennes autorisations de l'agent. Après chaque phase validée : fichiers, message anglais, commandes manuelles ; attendre confirmation commit ET push avant d'enregistrer la publication, puis autorisation distincte pour la phase suivante. |
| 18/12/2026 | Premier commit et push confirmés réussis par l'utilisateur ; M01 autorisée, uniquement M01-01 | HEAD local lu sans modification : 534f511f121431d4d0cb48f7917ba649d268bc5e. Succès du push selon confirmation utilisateur, sans nouvelle interrogation réseau. |
| 18/12/2026 | M01-01 réutilise les effectifs M00 sous condition d'égalité SHA-256 ; copie des neuf fichiers décompressés | Pas de recomptage CSV ni audit ZIP/XML répété. Lecture XLSX bornée nouvelle ; réconciliation métier prévue en M01-03. Registre local avec licences et dates non établies explicites. |
| 18/12/2026 | M01-02 : cœur météo issu du long fichier, enrichissement par date et contrôle des deux variables communes | Zéro écart réel sur 9 132 jours. Manquants non imputés ; avant 2000, les variables supplémentaires restent nulles et explicitement non fournies. Bornes thermiques larges de dépistage, sans estimation statistique apprise. |
| 18/12/2026 | M01-03 : IDs explicites, taux publié conservé, recalcul séparé et couverture sans imputation | Tolérance 0,01 point respectée ; hashes et mois des sources contrôlés. Réutilisation des lectures XLSX M01-01, pas de rapprochement cellule par cellule nécessaire aux anomalies observées (aucune hors tolérance). |
| 18/12/2026 | M01-04 : notebook PFE exécuté, transformations dans le module EDA et outils Jupyter facultatifs séparés | nbformat/nbclient/ipykernel et 25 distributions additionnelles figés hors runtime ; quatre figures complémentaires et HTML hors réseau. Source notebook sans sorties, copie exécutée locale. |
| 18/12/2026 | Agrégation mensuelle avec couverture stricte par variable et référence saisonnière 1981–2010 | Une somme partielle reste manquante ; aucune imputation ni SPI anticipé. Pentes 1981–2024 descriptives seulement, aucune sélection ML sur le test. M01 GO technique soumis à validation avant publication manuelle. |
| 18/12/2026 | M01 validée et publication GitHub réussie confirmée par l'utilisateur ; M02-01 autorisée seule | HEAD local constaté 5c7e20f49a8098939e4ce328a85792c0c94b4f6b ; résultat distant selon confirmation utilisateur, sans nouvelle interrogation réseau ni opération Git modificatrice. |
| 18/12/2026 | SPI-3 : Gamma MLE à loc=0, masse zéro explicite H(0)=q, référence filtrée avant cumul, fit/transform séparés | Garde-fous logiciels 20 cumuls valides/10 positifs, cas dégénérés sans score, bornage CDF 1e-10 tracé. Janvier/février : 29 cumuls réels, autres mois 30 ; validation climatologique et extrêmes réservés à M02-02. |
| 18/12/2026 | M02-01 approuvée ; M02-02 conserve calibration 1981–2010 et tous les extrêmes | AD bootstrap 499 réplications/mois avec réestimation, Holm sur 12 diagnostics ; alertes brutes février/mars conservées malgré absence de rejet corrigé. Queues incertaines et aucune validation météorologique indépendante ; aucune sélection de distribution sur les dates post-référence. |
| 18/12/2026 | M02-02 approuvée avec réserves ; M02-03 utilise classes continues WMO et indicateur mensuel SPI ≤ −1 | Pas d'arrondi, booléen/classe null si SPI absent ; flags de revue (extrême, hors plage ou pluie revue) sans suppression. Métadonnées rétrospectives exclues des entrées ML et de toute exclusion automatique des dates ; CSV/sidecar locaux avec version/hash, pas de dépendance Parquet ni mutation Git. |

| 18/12/2026 | M02-03 approuvée ; gel M02-SPI3-v1 et GO technique avec réserves | CSV reproduit en mémoire sans réécriture, calibration 1981–2010 et extrêmes préservés, invariance à l'avenir contrôlée. 119 suspectes = 84 calibration seule + 32 confirmation seule + 3 communes ; les 35 confirmations sont un sous-ensemble, pas un motif d'exclusion automatique. Publication manuelle préparée ; M03 requiert autorisation explicite. |

| 19/12/2026 | Clôture M02 approuvée avec réserves ; instruction explicite de commit/push pour cette publication | Cette autorisation ponctuelle prévaut sur la règle antérieure de publication manuelle pour M02 ; elle ne constitue pas une modification générale de la règle ni une autorisation M03. Les restrictions de l'environnement restent applicables. |

| 19/12/2026 | Publication M02 confirmée sur master, hash 416205d1591922aed7cddb0f48636a515ec7e139 ; M03-01 seule autorisée | HEAD local concordant et état initial propre ; push selon confirmation utilisateur, sans interrogation distante ni mutation Git. |
| 19/12/2026 | Backtest rétrospectif explicitement approuvé faute de dates de publication NASA | nominal_issue_date théorique en fin de mois, actual_issue_date inconnue ; critère temporel clarifié dans ROADMAP et contrats. Aucune validation opérationnelle revendiquée. |
| 19/12/2026 | M03-01 : 10 features prédéfinies, anomalie 1981–2010 et splits par cible, test scellé avant entraînement | 96/36/36 exemples ; aucune exclusion qualité ni feature de revue. Pas de scaler, imputation ML, modèle ou métrique de test. Toute modification d'un export scellé nécessite revue/version explicite. |

| 19/12/2026 | M03-01 approuvée ; M03-02 limitée aux baselines et Ridge alpha 1/10/100, métrique principale MAE validation | Configuration fixée avant métriques réelles ; StandardScaler train seul, solveur SVD déterministe, pas de recherche large ni modèle complexe. Candidat alpha=1 retenu, presque à égalité avec 10 ; aucune signification statistique de l'écart prétendue. Test seulement hashé, jamais parsé/évalué ; aucun refit train+validation avant test. |

| 19/12/2026 | M03-02 approuvée ; évaluation finale unique du Ridge alpha=1 sans nouvelle optimisation | Protocole diagnostique avant ouverture du test, trois méthodes et 36 dates identiques ; cache immuable pour rejouer les rapports sans réévaluer. Ridge gagne globalement mais rappel sec 25 %, influence des extrêmes/réserves clairement séparée de la performance moyenne. Aucun ajustement de seuil, nettoyage arbitraire ou probabilité/intervalle non validé. |

| 19/12/2026 | M03-03 approuvée avec réserves ; M03-04 sans réentraînement ni optimisation test | JSON issu des paramètres archivés train seul ; équivalence contrôlée sur validation, export des seules prédictions test existantes. Contrat forecast rétrospectif explicite, disponibilité réelle inconnue, fraîcheur 2024 affichée. |
| 19/12/2026 | Exécution autonome des tâches dans chaque jalon autorisé, validation manuelle en fin de jalon | Demande utilisateur remplaçant les anciennes validations par tâche dans AGENTS ; documentation technique et entretien à chaque tâche, tests/rigueur/reproductibilité conservés, communication concise et opérations non redondantes. Commit/push toujours manuels ; M04 non autorisée. |

| 22/12/2026 | Clôture M03 approuvée avec réserves ; M04 autorisée | Réponse « oui » de l'utilisateur à la question portant sur la publication 12492eb, la validation de M03 et le démarrage de M04. HEAD et référence locale origin/master concordants, distant non interrogé. |
| 22/12/2026 | M04 : Streamlit sur fichiers vérifiés par SHA-256, repère de coordonnées sans fond de carte | Fonctionnement hors ligne, aucune dépendance ajoutée. Un seul point météo et coordonnées des barrages non vérifiées : pas de carte de risque. Incertitude F03 affichée comme non estimable. |
| 22/12/2026 | Clôture M04 approuvée, publication 60b55de confirmée ; M05 autorisée | Réponse « Oui, démarre M05 » à la question portant sur la validation M04, le push et le démarrage de M05. |
| 22/12/2026 | M05 : à poids égaux, partage au prorata des demandes restantes ; écran sans lecture de données observées | Le programme linéaire a alors plusieurs optima ; éviter qu'un ordre de liste décide. Isolation des hypothèses fictives. |
| 22/12/2026 | M06 autorisée | « Oui, démarre M06 ». |
| 22/12/2026 | Reconstruction : restaurer trois horodatages après vérification exacte, sans modifier le code gelé | Les horodatages inclus dans les empreintes empêchaient toute reconstruction ; changer la recette aurait modifié rétroactivement les versions. |
| 22/12/2026 | README réécrit en anglais ; ancien contenu conservé dans docs/development_log.md | Documentation finale lisible par un tiers. |
| 24/12/2026 | Amélioration post-MVP : GitHub Actions, Ruff et rangement des notes de publication | Demande de rendre le projet plus professionnel puis « Oui, commence ». Hors roadmap : compteurs inchangés. Ruff est un outil de développement seul (requirements-dev.txt), limité aux règles d'erreur pour ne pas réécrire le code figé. |
| 24/12/2026 | Choix d'une licence reporté | « passer cet etape » ; aucune licence accordée pour l'instant. |
| 24/12/2026 | Docker reporté | « evité docker maintenant » ; fichiers conservés localement, non testés, non commités. |

## Journal de sessions (append-only)

### Entrée 000 — 18/12/2026 — préparation documentaire
- Travail : création de la roadmap, instructions d'agent, registre initial ; intégration des données déjà auditées et du cahier des charges.
- Tâches de développement validées : aucune.
- Tests de code exécutés : aucun.
- Point d'arrêt : avant M00-01.
- Prochaine action : ouvrir le dépôt, vérifier les entrées et démarrer M00-01.

### Modèle d'entrée à dupliquer à chaque session

- Date/heure et phase :
- Tâche(s) et objectif :
- Changements (fichiers / fonctions / commit si disponible) :
- Commandes réellement exécutées et résultat :
- Résultats mesurés, provenance et limitations :
- Critères de tâche satisfaits / non satisfaits :
- Statuts modifiés + raison :
- Bloqueurs et décisions :
- Avancement MVP/V1 recalculé :
- Jalon GO / NO_GO / NON_ATTEINT et justification :
- Prochaine action exacte :

### Entrée 001 — 18/12/2026 — M00-01
- Lecture intégrale des documents Markdown, de la notice et des 11 pages du cahier des charges. Aucun code ni test antérieur présent.
- Plan exécuté : inspection des entrées, environnement, Git et création du registre reproductible ; passage EN_COURS puis VALIDE technique. Validation utilisateur de la poursuite en attente.
- Fichiers modifiés : AGENTS.md (consignes utilisateur harmonisées), ROADMAP.md (critère adapté), README.md, PROGRESS.md. Créés : .gitignore, scripts/inspect_inputs.py, docs/input_inventory.json, INTERVIEW_PREPARATION.md.
- `python -X utf8 scripts/inspect_inputs.py` : PASS, 9 fichiers non vides, tailles et SHA-256 consignés, CSV de 16 071 / 9 132 / 605 / 3 lignes ; quatre XLSX lisibles avec CRC ZIP et XML valides. Cinq barrages, 121 dates, aucune clé date–barrage dupliquée, 8 novembre absent. Lecture métier XLSX et QA détaillée restent en M01.
- Environnement : Python 3.11.0 fonctionnel, pip 25.1.1, Git 2.47.0.windows.2. `py --list` ne trouve pas Python ; utiliser `python`. pandas/pytest/pypdf détectés globalement, openpyxl absent ; aucun environnement isolé installé. Aucune suite pytest exécutée à cette étape d'inventaire.
- Git : dépôt absent initialement ; `git init` réussi, identité globale nom/email présente et inchangée ; `git remote -v` vide. Authentification GitHub NON_TESTEE ; aucun commit ni push. `git check-ignore inputs/nasa_marrakech_1981_2024.csv .env .venv/test` confirme les trois exclusions. Création des fichiers et de Git confirme les droits locaux d'écriture.
- Incidents : lecture PDF initialement bloquée par cp1252, réussie avec `python -X utf8` ; commande exploratoire CSV invalide remplacée par le script. Aucun changement des fichiers d'entrée.
- Décision du 18/12/2026 : neuf fichiers déjà décompressés présents, ZIP annoncé absent. M00-01 adapté à leur inventaire et empreintes ; M01-01 utilisera une copie vérifiée si le ZIP reste absent. Impossible de vérifier l'empreinte ou l'intégrité de l'archive d'origine. Aucune équivalence binaire prétendue. Pas de changement des dénominateurs ni de validation scientifique revendiquée.
- Critères adaptés M00-01 satisfaits ; jalon M00 NON_ATTEINT, M00-02 à M00-04 A_FAIRE. MVP 1/28 (3,57 %), V1 0/19 (0 %).
- Prochaine action exacte : attendre validation explicite de M00-01, puis M00-02 : installer l'environnement minimal.

### Entrée 002 — 18/12/2026 — M00-02
- Autorisation : utilisateur valide explicitement M00-01 et demande uniquement M00-02, avec vérifications essentielles.
- Inspection : documents relus, inventaire M00-01 comparé aux neuf SHA-256 actuels (inchangés), Git toujours sans commit/distant, aucun environnement préexistant écrasé.
- Passage EN_COURS puis VALIDE technique : venv neuf Python 3.11.0, packaging src installable en mode éditable, huit dépendances directes MVP, lock complet, chemins et point Marrakech configurés. Pas de modules métier anticipés.
- Créés : pyproject.toml, requirements.txt, requirements.lock, src/aquamind/__init__.py, configs/project.toml, tests/test_environment.py, docs/m00_02_checks.md ; .venv local ignoré. Modifiés : .gitignore, README.md, INTERVIEW_PREPARATION.md et PROGRESS.md.
- Versions directes installées : numpy 2.4.6, pandas 3.1.2, scipy 1.17.1, scikit-learn 1.9.1, openpyxl 3.1.5, plotly 7.2.0, streamlit 1.68.0, pytest 9.2.0. Setuptools 80.9.0 pour le build ; autres versions transitives et pip dans requirements.lock.
- Tests réellement exécutés : import aquamind et modules MVP par pytest : 1 passed in 4.58s ; pip check : No broken requirements found. Réapplication du lock --no-index : succès, versions déjà satisfaites. Commandes et limites détaillées dans docs/m00_02_checks.md. Aucun test secondaire ni entraînement.
- Choix : Plotly suffit aux graphiques ; SciPy suffit au SPI et solveur ; pas de matplotlib, XGBoost, outil profond, cloud ou bibliothèque géospatiale ajoutés. TOML lu par Python standard ; chargement, validation de config, contrats et périodes scientifiques réservés à M00-03.
- Incident d'exécution : une longue commande PowerShell de génération du rapport est restée sans démarrer Python ; interrompue, remplacée par commandes courtes et rapport explicite. Aucun échec d'installation ou de test.
- Limites : vérifié sous Windows/Python 3.11.0 uniquement ; première installation avec réseau, réapplication du lock hors réseau dans le même venv. Pas de validation d'une application ou méthode scientifique à cette étape. Aucun commit/push.
- Décision du 18/12/2026 : huit dépendances directes nécessaires au MVP, versions exactes conservées ; transitive Streamlit acceptée sans ajout de service V1. Périmètre et dénominateurs inchangés.
- Avancement : MVP 2/28 (7,14 %), V1 0/19 (0 %). Jalon M00 NON_ATTEINT : M00-03 et M00-04 restent A_FAIRE. Aucun blocage actuel.
- Prochaine action exacte : attendre validation explicite de M00-02, puis M00-03 : fixer les contrats et la structure.

### Entrée 003 — 18/12/2026 — M00-03
- Autorisation : utilisateur valide M00-02 et autorise uniquement M00-03, structure simple et vérifications essentielles.
- Inspection : documentation relue, configuration et code existants inspectés, état Git sans commit examiné ; précédentes preuves conservées. Tâche passée EN_COURS avant implémentation.
- Livrables créés : src/aquamind/config.py ; data/__init__.py et data/contracts.py ; features/__init__.py, models/__init__.py, scenarios/__init__.py ; tests/test_contracts.py ; docs/data_contracts.md et docs/m00_03_checks.md. Modifiés : configs/project.toml, README.md, INTERVIEW_PREPARATION.md, PROGRESS.md.
- Fonctions : load_config/validate_config/project_path, sans effet d'écriture, contrôle chemins/coordonnées/protocole SPI-3(t+1)/ordre temporel ; validate_climate_daily sans conversion ni imputation. Six schémas, dates/unités/identifiants/statuts et noms exacts des sorties documentés ; référence 1981–2010 et splits par mois cible 2011–2018/2019–2021/2022–2024 configurés.
- Tests : `python -m aquamind.config` via .venv : PASS ; `python -m pytest -q` via .venv : 11 passed in 3.01s. Détail et commande reproductible dans docs/m00_03_checks.md. Recalcul des neuf SHA-256 : sources inchangées.
- Revue : sentinelle -999 interdite dans une table préparée, à convertir explicitement en null par le futur ETL ; pluie négative conservable uniquement avec indicateur de qualité. Les fixtures sont fictives et isolées dans les tests. Aucun résultat scientifique généré.
- Décision : pas de bibliothèque ni service ajouté, pas de module V1 ; premiers contrats documentés, un validateur exécutable, contrôles métier complémentaires au fil de M01–M05. Aucun changement du périmètre ou des dénominateurs.
- Limites : les schémas des autres tables ne sont pas encore validés à l'exécution ; l'ordre des périodes ne suffit pas à démontrer l'absence de fuite dans les futurs traitements. Aucune anomalie bloquante rencontrée, aucun commit/push.
- Critères M00-03 satisfaits : structure modulaire minimale, README/commandes, configuration validée, premier contrat testé et entrées intactes. Statut VALIDE technique, attente de validation utilisateur.
- Avancement : MVP 3/28 (10,71 %), V1 0/19 (0 %). Jalon M00 NON_ATTEINT : M00-04 A_FAIRE, non commencée.
- Prochaine action exacte : attendre validation explicite de M00-03, puis M00-04 : valider le jalon initial.

### Entrée 004 — 18/12/2026 — M00-04 et point d'arrêt M00
- Autorisation : M00-03 validée par l'utilisateur ; clôture M00 demandée rapidement. Préparer uniquement le premier commit/push, attendre approbation avant leur exécution et avant M01.
- Inspection : documentation et preuves précédentes revues, état Git sans historique/index ni distant confirmé. Tâche EN_COURS avant modifications ; pas de nouveau besoin justifiant la relance des 11 tests M00-03.
- Défaut découvert : règle .gitignore data/ masquant src/aquamind/data. M00-02 réouverte EN_COURS, puis revalidée après correction /data/ et vérification des deux fichiers candidats au commit. /inputs/ et /artifacts/ également ancrés à la racine ; PDF local exclu en attente de droits de redistribution. Aucun module déjà testé modifié.
- Livrables : scripts/verify_project.py (contrôles rapides, option --tests, logs JSON distincts et code retour), docs/m00_04_checks.md, docs/data_sources.md, docs/m00_release_plan.md, docs/first_commit_message.txt, docs/m00_commit_files.txt. Modifiés : .gitignore, README.md, INTERVIEW_PREPARATION.md, PROGRESS.md. Aucune dépendance ajoutée.
- Commande réellement exécutée : `.venv/Scripts/python.exe -X utf8 scripts/verify_project.py` : PASS environnement isolé/import/49 versions lock, PASS configuration, PASS neuf tailles/SHA-256. Log créé : artifacts/reports/checks/20261218T141647986718Z.json. Pas de pytest exécuté dans cette session ; preuve réutilisée : 11 passed in 3.01s en M00-03.
- Publication : exclusions vérifiées par git check-ignore, code data visible dans git ls-files --others --exclude-standard. Recherche ciblée de signatures de secrets par rg sans fichier correspondant. Index vide, aucun commit ni push ; message prévu : feat: initialize AquaMind AI project.
- URL fournie en réponse : https://github.com/LaassriaAbdellah/AquaMind_AI.git. `git remote add origin` échoue car .git/config non inscriptible ; `git ls-remote --heads --tags` directement sur l'URL échoue (GitHub port 443 inaccessible). Aucun distant ajouté ; authentification/historique/existence non vérifiés. Blocage de publication R07, pas de contournement des permissions.
- Critères M00-04 satisfaits : M00-01..03 validées, commandes et mécanisme de logs exécutables, registre/état/prochaine action documentés ; GO technique pour le jalon initial. Publication séparée en attente d'approbation et d'accès ; pas une recette de MVP.
- Avancement : MVP 4/28 (14,29 %), V1 0/19 (0 %), M00 4/4. Toutes les tâches M01 restent A_FAIRE.
- Prochaine action exacte : attendre validation explicite de M00-04 et du premier commit/push ; après rétablissement des accès, configurer/inspecter le distant, créer le commit et vérifier le push autorisés, consigner leurs résultats réels. Commencer M01-01 uniquement sur autorisation explicite (copie vérifiée si ZIP absent).

### Entrée 005 — 18/12/2026 — validation M00 et autorisation de publication
- L'utilisateur valide entièrement M00 et autorise le premier commit/push vers le dépôt fourni. M01 reste soumise à une confirmation ultérieure distincte.
- Aucune vérification répétée, aucune nouvelle tentative Git : les refus d'écriture .git/config et d'accès réseau ont déjà été constatés en entrée 004. La politique de cette session interdit toute demande d'élévation ; aucune approbation supplémentaire ne peut lever ces restrictions depuis l'agent.
- PROGRESS.md actualisé pour enregistrer la validation et l'autorisation. Les commandes manuelles exactes sont fournies pour le terminal PowerShell VS Code ; manifeste et message de commit déjà préparés conservés.
- Commit et push : NON_EXECUTES par l'agent. Identifiant de commit et résultat de publication inconnus jusqu'au retour du terminal utilisateur. Aucun résultat inventé.
- Avancement inchangé : MVP 4/28 (14,29 %), V1 0/19 (0 %). Jalon M00 GO approuvé ; toutes les tâches M01 restent A_FAIRE.
- Prochaine action exacte : exécuter manuellement le commit/push autorisés, communiquer leur résultat et identifiant ; attendre ensuite une confirmation distincte avant M01-01.

### Entrée 006 — 18/12/2026 — Git/GitHub exclusivement manuels
- Demande utilisateur : interdire désormais toute commande Git modificatrice ou publication par l'agent ; réserver ces opérations au terminal VS Code de l'utilisateur.
- AGENTS.md harmonisé : ancienne consigne d'initialisation/commit/push par l'agent remplacée par une règle explicite, couvrant aussi les outils indirects et l'écriture dans .git. Inspections en lecture seule et édition normale des fichiers du projet restent possibles.
- Procédure après phase validée : liste des fichiers, message de commit anglais, commandes manuelles ; attendre confirmation de réussite du commit et du push avant d'enregistrer leur résultat réel. Autorisation distincte nécessaire pour commencer la phase suivante.
- Fichiers modifiés : AGENTS.md et PROGRESS.md uniquement. Aucune commande Git exécutée ; aucun test relancé pour ce changement documentaire. La présente entrée enregistre une décision, pas une réussite de publication.
- Avancement inchangé : MVP 4/28 (14,29 %), V1 0/19 (0 %), M00 GO validé. Publication toujours non confirmée ; M01 non commencée.
- Prochaine action exacte : attendre la confirmation utilisateur du commit et du push manuels, puis mettre à jour leur statut et identifiant dans PROGRESS.md ; attendre une autorisation distincte avant M01-01.

### Entrée 007 — 18/12/2026 — publication M00 confirmée et M01-01
- Confirmation utilisateur : premier commit et push GitHub réussis ; démarrage M01 autorisé, uniquement M01-01. Publication enregistrée sans nouvelle vérification distante. HEAD local lu : 534f511f121431d4d0cb48f7917ba649d268bc5e. Aucune commande Git modificatrice exécutée ; git status/log en lecture seule uniquement.
- Inspection : documents/config/code et preuves M00 consultés ; data/raw absent initialement ; archive non fournie, adaptation à la copie vérifiée conservée. M01-01 passée EN_COURS avant implémentation.
- Créés : src/aquamind/data/prepare_raw.py, tests/test_prepare_raw.py, docs/m01_01_checks.md. Modifiés : README.md, INTERVIEW_PREPARATION.md, PROGRESS.md. Générés localement : neuf copies sous data/raw avec noms/sous-dossier d'origine, data/raw/manifest.json et data/interim/source_registry.csv (9 lignes).
- Fonctions : verify_file, copy_verified et prepare_raw ; vérification des sources et copies existantes avant écriture, création exclusive, réutilisation d'un fichier identique sans réécriture, refus d'une divergence. source_metadata consigne URLs, licences déclarées et limites sans acquisition externe.
- Exécution : `.venv/Scripts/python.exe -X utf8 -m aquamind.data.prepare_raw` PASS, 9 copiés et 0 réutilisés ; 6 787 827 octets de copies sources. Manifest UTC 2026-12-18T14:39:41.026900+00:00. Neuf sources conformes aux SHA-256 et tailles M00, aucun original ni inventaire remplacé.
- Effectifs réutilisés, non recomptés : NASA 16 071 et 9 132 ; barrages CSV 605 ; catalogue Sentinel 3. En-têtes et premières lignes CSV lus. Les trois produits Sentinel ont une date de scène 2024-05-30 ; pas de bandes raster. Quatre XLSX ouverts en lecture seule avec aperçu borné de cinq lignes/huit colonnes par feuille ; rapprochement métier repoussé à M01-03.
- Tests ciblés : `.venv/Scripts/python.exe -m pytest -q tests/test_prepare_raw.py` : 3 passed in 0.92s ; fidélité/préservation/réutilisation et refus de sources ou destinations divergentes. Fixtures fictives isolées. Aucun test M00 redondant relancé.
- Provenance/licences : notice conservée ; ODbL et attribution ABH, NASA avec politique de citation sans licence inventée, termes Sentinel/notice inconnus explicites. Date d'inspection M00 distinguée d'une date de téléchargement inconnue ; périodes XLSX tirées des noms documentés et identifiées comme telles.
- Critères M01-01 satisfaits : manifest et registre produits, NASAs/CSV/XLSX lus, effectifs vérifiés par rattachement à des fichiers strictement identiques, données brutes préservées. Aucun nettoyage ni imputation ni analyse scientifique prétendus. Aucun blocage actuel.
- Statut M01-01 VALIDE technique. MVP 5/28 (17,86 %), V1 0/19 (0 %). Jalon M01 NON_ATTEINT : M01-02..04 restent A_FAIRE. Pas de nouveau commit/push demandé à cette étape intermédiaire.
- Prochaine action exacte : attendre validation explicite de M01-01, puis M01-02 — normaliser la météo.

### Entrée 008 — 18/12/2026 — M01-02, normalisation météo
- Autorisation : M01-01 validée et M01-02 seule demandée. Documents/état Git lus, entrées brutes et contrat existant réutilisés ; statut EN_COURS avant développement. Changements non commités des tâches précédentes préservés.
- Créés : src/aquamind/data/weather.py, tests/test_weather.py, docs/m01_02_checks.md. Modifiés : README.md, docs/data_contracts.md, INTERVIEW_PREPARATION.md, PROGRESS.md. Pas de dépendance ajoutée ni opération Git modificatrice.
- Fonctions livrées : normalize_nasa (dates strictes, types numériques, manquants, doublons et anomalies), combine_nasa (calendrier quotidien unique, comparaison du chevauchement, provenance/qualité), prepare_weather (hashes bruts, export, relecture de contrôle et rapport JSON).
- Commandes : `.venv/Scripts/python.exe -X utf8 -m aquamind.data.weather` : PASS ; `.venv/Scripts/python.exe -m pytest -q tests/test_weather.py tests/test_contracts.py` : 16 passed in 2.62s. Relance de la normalisation après finalisation du rapport/plages et traitement des trous optionnels, sans relancer les anciens tests d'environnement/copie brute.
- Résultat : data/interim/climate_daily.csv, 16 071 jours uniques du 01/01/1981 au 31/12/2024, une maille Marrakech. Chevauchement 9 132 jours, zéro écart pluie/température (max absolu 0,0), zéro doublon source/sortie, zéro trou temporel et zéro sentinelle/numérique invalide dans les entrées réelles. Aucune anomalie retenue par les garde-fous ; 16 071 lignes ok selon ces seuls contrôles.
- Pluie/température complètes ; cinq variables supplémentaires disponibles sur 9 132 jours seulement, chacune avec 6 939 nulls avant 2000, statut not_provided. Aucun remplissage, moyenne des sources, ajustement statistique, agrégation mensuelle ou entraînement. Unités et LST conservés conformément à la notice ; pas de facteur numérique requis.
- Rapport : artifacts/reports/weather_normalization.json, UTC 2026-12-18T14:49:42.026904+00:00 ; SHA-256 sortie e47d9df0c28745c0e98422a6bb0a235f47e14681e25d59736e52ca0fcb73739e. CSV relu, contrat validé et égalité avec la table calculée contrôlée. Hashes des deux bruts conformes à M00, aucune écriture des originaux/bruts/inventaires.
- Contrat enrichi de source_file, extra_source_file, quality_notes et optional_data_status ; premier export, aucune migration antérieure. Tests avec fixtures fictives isolées couvrant les anomalies non présentes dans les fichiers réels. Aucun blocage ; les seuils thermiques sont des garde-fous larges, pas une validation climatique locale.
- Critères M01-02 satisfaits, statut VALIDE technique ; tableau quotidien exploitable pour les étapes futures, pas encore un dataset supervisé SPI. MVP 6/28 (21,43 %), V1 0/19 (0 %). Jalon M01 NON_ATTEINT, 2/4 tâches ; M01-03 et M01-04 A_FAIRE.
- Prochaine action exacte : attendre validation explicite de M01-02, puis M01-03 — normaliser et contrôler les barrages.

### Entrée 009 — 18/12/2026 — M01-03, normalisation barrages
- Autorisation : utilisateur valide M01-02 et demande uniquement M01-03. Documentation/config/contrats et état Git lus ; travail précédent non commité préservé. Tâche marquée EN_COURS avant implémentation.
- Créés : configs/dams.toml, src/aquamind/data/dams.py, tests/test_dams.py, docs/m01_03_checks.md. Modifiés : src/aquamind/data/contracts.py, docs/data_contracts.md, README.md, INTERVIEW_PREPARATION.md, PROGRESS.md. Aucun ajout de dépendance.
- Livré : normalize_dams, prepare_dams, validate_dam_observation ; cinq identifiants stables avec libellés d'origine ; dates ISO, numériques explicites et unités Mm³/% ; contrôle des références sources et périodes ; doublons exacts comptés, conflits rejetés ; missingness et anomalies physiques/taux/changements de capacité signalés sans écrêtage ni imputation.
- Commandes exécutées via .venv : `python -X utf8 -m aquamind.data.dams` PASS ; `python -m pytest -q tests/test_dams.py tests/test_contracts.py` : 20 passed in 1.57s. Dix cas barrages essentiels et dix contrats existants ; pas de répétition des anciens tests météo/copie/environnement. Fixtures fictives isolées.
- Résultat réel : data/interim/dam_observation.csv, 605 lignes, cinq barrages, 121 dates entre 01/08 et 30/11/2026 (122 jours calendaires). Aucun doublon, champ numérique manquant, sentinelle, numérique invalide ou infini ; capacités positives/stables, réserves et taux dans les plages contrôlées ; 605 lignes ok selon ces contrôles.
- Absence confirmée du 08/11/2026 pour chaque barrage, visible dans le rapport et conservée sans ajout de ligne. Taux recalculé stocké séparément ; écart maximum 0.009415109666932153 point, sous tolérance 0.01 ; zéro dépassement, taux publiés inchangés.
- Provenance : hashes M00 vérifiés sur CSV et quatre XLSX, registre et mois des sources contrôlés. Lectures XLSX M01-01 réutilisées, pas de rapprochement intégral des cellules revendiqué : aucune anomalie constatée n'en exigeait à cette étape. Originaux/bruts/registre préservés, pas de coordonnées inventées ni fusion avec la météo.
- Rapport artifacts/reports/dam_normalization.json UTC 2026-12-18T14:58:03.647284+00:00 ; CSV relu/validé/comparé à la table calculée. SHA-256 sortie 18cd7d68485c01be34c8a44cd823187cde2251846a2234c792309299f96e5fd0. Schéma complété avec champs d'audit et provenance, premier export barrages sans migration antérieure.
- Critères M01-03 satisfaits ; aucun blocage. Statut VALIDE technique, attente validation utilisateur. MVP 7/28 (25 %), V1 0/19 (0 %). Jalon M01 NON_ATTEINT, 3/4 tâches ; M01-04 A_FAIRE. Pas d'EDA ni de prévision hydrologique anticipée ; aucune opération Git modificatrice.
- Prochaine action exacte : attendre validation explicite de M01-03, puis M01-04 — produire l'EDA et les contrôles qualité.

### Entrée 010 — 18/12/2026 — M01-04 et point d'arrêt M01
- Autorisation : M01-03 validée ; EDA/statistiques/graphiques, notebook de présentation et agrégation mensuelle demandés ; préparer la clôture M01, attendre validation avant publication manuelle. M02 non autorisée.
- Inspection : documentation, modules et tables préparées, état Git et disponibilité Jupyter vérifiés. Aucun travail existant écrasé. M01-04 passée EN_COURS avant modifications ; preuves M01-01..03 réutilisées après égalité des hashes préparés.
- Créés : src/aquamind/data/eda.py, tests/test_eda.py, notebooks/01_data_quality_and_eda.ipynb, scripts/create_eda_notebook.py, scripts/run_eda_notebook.py, requirements-notebook.txt et requirements-notebook.lock, docs/m01_04_checks.md, docs/m01_release_plan.md, docs/m01_commit_message.txt, docs/m01_commit_files.txt. Modifiés : configs/project.toml, src/aquamind/config.py (chemin mensuel validé), README.md, docs/data_contracts.md, INTERVIEW_PREPARATION.md, PROGRESS.md.
- Fonctions réutilisables : aggregate_monthly, annual_summary, dam_summary, make_figures et run_eda. Export de data/processed/climate_monthly.csv : 528 mois complets, 1981–2024, somme pluie/moyenne température, jours attendus/valides/couvertures/flags distincts ; aucune agrégation partielle acceptée. Pas de SPI ni de cumul trois mois anticipé.
- Présentation : quatre figures complémentaires (variabilité annuelle, saisonnalité de référence, couverture et réserves), statistiques descriptives et variations des cinq barrages. HTML interactifs hors réseau, CSV statistiques, QA/summary JSON et copie du notebook exécuté sous artifacts/reports/eda/. Originaux, bruts et tables intermédiaires inchangés ; aucune jointure météo 1981–2024/barrages 2026.
- Outils facultatifs installés pour satisfaire la demande notebook : nbformat 5.11.1, nbclient 0.11.0, ipykernel 7.4.0 ; 25 distributions supplémentaires figées dans le lock optionnel incluant le runtime inchangé. Pas de serveur Jupyter complet ni d'ajout à requirements.txt. pip check : No broken requirements found.
- Commandes réellement exécutées : module EDA puis création initiale du notebook ; scripts/run_eda_notebook.py exécuté avec vrai noyau .venv : 10 cellules PASS, quatre sorties Plotly. Après finalisation des couvertures par variable, rapport et légendes, notebook réexécuté avec succès ; source conservé sans sorties. Dernier summary UTC 2026-12-18T15:18:06.327949+00:00 ; SHA-256 mensuel 5c475aabcc56c072c9fb2cb1595524cd7f8760ab98233dac7cbe1f1e25d7af4f.
- Tests finaux ciblés : tests/test_eda.py et les deux tests configuration existants après ajout du chemin mensuel : 9 passed in 1.64s. Couvrent mois complet/bissextile, somme/moyenne, jour/mois absent, frontière partielle, null/anomalie, indépendance pluie/température et chemins/config. Aucun ancien test météo/barrages/copies relancé. CSV mensuel relu et comparé au calcul.
- Résultats : pluie annuelle moyenne 279,9105 mm ; minimum 134,99 mm en 1998, maximum 511,85 en 1996 ; température quotidienne moyenne 18,734 °C. Pentes annuelles descriptives +0,3066 °C/décennie et +5,9702 mm/décennie de pluie, sans significativité/causalité prétendue. Référence 1981–2010 : 30 mois par mois calendaire, janvier le plus arrosé, juillet le moins ; 88,44 % des pluies d'octobre à avril.
- Réserves : 172,358 à 164,921 Mm³ au total entre 01/08 et 30/11/2026, différence −7,437 Mm³, cinq diminutions ; aucune attribution aux flux/pluie indisponibles. Le manque du 08/11 reste visible dans la matrice et les ruptures des courbes. Absences optionnelles météo pré-2000 préservées.
- Incident mineur corrigé : quality_notes lu comme float si entièrement vide, conversion explicite en chaîne avant fillna ; notebook final exécuté sans ce warning pandas. Messages du noyau local sur TCP/arrêt du parent sans échec de cellule. Aucune inspection visuelle manuelle ou capture prétendue.
- Critères M01-04 satisfaits ; données préparées, agrégation complète, rapport QA/EDA/notebook reproductibles. Statut VALIDE technique. Jalon M01 GO technique : 4/4 tâches et M00 validées, pas de blocage critique ; validation utilisateur de clôture attendue. Limites géographiques/temporelles et absence de réconciliation intégrale XLSX inchangées ; MVP non achevé.
- Avancement : MVP 8/28 (28,57 %), V1 0/19 (0 %). Publication M01 préparée (fichiers/message/commandes) mais non effectuée ; toutes les opérations Git modificatrices réservées à l'utilisateur.
- Préparation finale : 28 fichiers candidats, aucun data/inputs/artifacts/venv ; recherche ciblée de signatures de secrets sans correspondance. Validation nbformat source/exécuté PASS, source sans sorties, quatre sorties MIME Plotly et aucune erreur de cellule. Aucun commit ni push exécuté.
- Prochaine action exacte : attendre validation explicite de M01-04 et clôture M01 ; l'utilisateur effectue puis confirme commit ET push avant d'enregistrer leur réussite. M02-01 — implémenter SPI-3 — uniquement après autorisation distincte.

### Entrée 011 — 18/12/2026 — publication M01 confirmée et M02-01 SPI-3
- L'utilisateur valide M01 et confirme sa publication réussie sur GitHub ; autorise uniquement M02-01. PROGRESS actualisé en conséquence, HEAD local lu : 5c7e20f49a8098939e4ce328a85792c0c94b4f6b ; réussite distante selon sa confirmation. État Git initial propre, aucune mutation Git ou réseau Git exécutée.
- Documentation/config/entrée mensuelle et preuves M01 inspectées ; M02-01 EN_COURS avant développement. Guide SPI WMO et documentation primaire SciPy consultés en lecture pour la méthode ; liens et conventions dans docs/spi3_method.md. Pas de nouvelle acquisition de données.
- Créés : src/aquamind/features/spi.py, tests/test_spi.py, docs/spi3_method.md et docs/m02_01_checks.md. Modifiés : README.md, INTERVIEW_PREPARATION.md, PROGRESS.md. Aucune dépendance ni modification du notebook M01.
- Fonctions pures : accumulate_rainfall (calendrier mensuel et fenêtre arrière de trois mois), fit_spi3 (12 Gamma MLE sur positifs, loc=0, q empirique, 1981–2010 filtré avant cumul), transform_spi3 (CDF mixte, quantile normal, paramètres figés). MVP un grid_id par appel ; manque de pluie/coverage invalidant la fenêtre, sans intervention de température.
- Cas non admissibles : référence entièrement nulle, constante positive, insuffisante ou ajustement instable signalés sans SPI inventé. Seuils de tentative de fit enregistrés : 20 cumuls valides, 10 positifs ; ce sont des garde-fous, pas une validation statistique. CDF bornée entre 1e-10 et 1−1e-10, activation signalée suspecte.
- Exécution via .venv : `python -m pytest -q tests/test_spi.py` : 10 passed in 2.30s ; `python -X utf8 -m aquamind.features.spi` : calcul réussi, 528 mois/526 scores finis, premiers mois 1981-01 et 1981-02 manquants. Les 12 ajustements aboutissent, effectifs janvier/février 29, autres mois 30 ; aucun cumul de référence exactement nul, aucune activation du bornage.
- Tests essentiels : cumul causal, trous calendaires/coverage, conservation d'entrée, dates/doublons/négatifs refusés, référence dégénérée, CDF Gamma analytique avec masse zéro et quantile normal, bornage explicite, invariance à la modification des observations après 2010 et rechargement JSON identique. Fixtures fictives isolées ; pas de suites M01 relancées. Relance après ajout de l'empreinte de référence à l'identifiant, mêmes scores.
- Sorties locales de revue sous artifacts/reports/spi3/ : calibration.json, implementation_values.csv, implementation_summary.json. Calibration spi3-gamma-mle-v1-3b63d37eead02c1e, SciPy 1.17.1 ; dernière exécution UTC 2026-12-18T16:04:34.260157+00:00. Empreinte de référence/versions/paramètres/q/effectifs conservés ; hash de climate_monthly conforme à M01. Aucune entrée ni ancien rapport remplacé.
- Résultats : plage calculée −2.940830 à +5.320033 ; mars 1981 cumul 67.02 mm → SPI −0.707623. Maximum août 2023 +5.320033 conservé sans prétention de rareté validée ; adéquation/distribution/queues/29–30 effectifs à examiner en M02-02. Les indices dans 1981–2010 sont rétrospectifs ; futurs backtests seulement après référence.
- Critères M02-01 satisfaits : calculs réutilisables, calibration/version sauvegardées, cas manquants/dégénérés explicites, valeurs finies sur cas admissibles et tests temporels essentiels. Statut VALIDE technique, pas validation climatologique complète. Trace d'implémentation uniquement : aucune table métier drought_monthly/classes (M02-03), aucun diagnostic climatologique complet (M02-02), aucun gel M02-04 ni modèle prédictif anticipés.
- Avancement : MVP 9/28 (32,14 %), V1 0/19 (0 %). Jalon M02 NON_ATTEINT, 1/4 tâches ; M02-02..04 A_FAIRE. Aucun blocage de l'implémentation ; limites scientifiques documentées pour la prochaine validation.
- Prochaine action exacte : attendre validation explicite de M02-01, puis M02-02 — valider la climatologie.

### Entrée 012 — 18/12/2026 — M02-02 validation climatologique
- Autorisation : M02-01 explicitement validée ; M02-02 seule autorisée, référence 1981–2010 et extrêmes à conserver, pas de commit/push. Lecture des instructions, roadmap, registre, preuves M02-01, modules et dépendances existants ; état Git lu sans mutation. M02-02 passée EN_COURS avant développement.
- Créés : src/aquamind/features/spi_validation.py, tests/test_spi_validation.py et docs/m02_02_checks.md. Modifiés : docs/spi3_method.md, README.md, INTERVIEW_PREPARATION.md et PROGRESS.md. Aucune dépendance ajoutée ; aucun changement de spi.py, de la calibration, des données, de la trace M02-01 ou du notebook M01.
- Fonctions livrées : holm_adjust, fit_diagnostic (effectifs, KS descriptif, AD bootstrap paramétrique), extreme_diagnostic (queues stables et sensibilité), validation_figures et validate_spi_climatology. Réplications statistiques explicitement fictives, distinctes des observations ; 499 par mois avec graines 20261218+mois et forme/échelle réestimées, seul loc=0 connu. Documentation primaire SciPy/WMO consultée et liée, sans acquisition de nouvelles données.
- Commande réelle `.venv\Scripts\python.exe -X utf8 -m aquamind.features.spi_validation` : PASS. Dernier summary UTC 2026-12-18T21:32:40.104998+00:00. Sorties locales artifacts/reports/spi3/validation/ : gamma_diagnostics.csv, summary.json, index.html, quatre figures HTML et bundle Plotly local. Contrôle structurel des quatre figures, liens index, bundle et hash de calibration : PASS ; aucune inspection visuelle manuelle prétendue.
- Tests réels `.venv\Scripts\python.exe -m pytest -q tests/test_spi_validation.py` : 3 passed in 2.26s. Correction Holm, queue analytique/sensibilité sans mutation et bootstrap sur fixture statistique fictive. Anciennes suites M01/M02-01 non relancées. Dernière modification du module limitée à l'étiquette explicite des simulations et au texte du rapport, puis génération finale réussie.
- Référence : janvier/février 29 cumuls, dix autres mois 30, aucun zéro. Février AD p=0,038 et mars p=0,012 : alertes brutes ; aucun rejet après Holm, minimum p corrigée 0,144. Moyennes SPI de référence −0,0139 à +0,0071, écarts-types 1,0114 à 1,0193, diagnostics internes à l'ajustement et non validation indépendante. Faible puissance et indépendance interannuelle supposée restent des limites.
- Extrême sec : janvier 1995, cumul novembre–janvier 11,35 mm contre moyenne de référence 118,114 mm ; SPI −2,940830. Source brute longue : 92 jours, même somme ; fichier court hors période. Sensibilité au retrait temporaire d'une année [−3,608 ; −2,883], pas un intervalle de confiance.
- Extrême humide : août 2023, juin–août 123,08 mm contre moyenne 9,905 mm et maximum 32,80 mm ; SPI +5,320033. Les deux exports NASA contiennent 101,74 mm le 27/06/2023 et reproduisent la somme ; ils ne constituent pas une vérité indépendante. Calcul de queue stable confirmé à 1,14e-10 près, sans bornage. Sensibilité [+5,222 ; +5,788], pas un intervalle de confiance ; survie Gamma 5,19e-8 non interprétable comme rareté réelle validée. Pluie intense réelle ou erreur/biais du produit restent des hypothèses non départagées.
- Décision : garder les douze Gamma avec réserves, aucun score supprimé/corrigé ni calibration modifiée. Comparaison à la trace et contrôle octet pour octet du JSON réussis ; empreinte calibration 2c31076eabca532cad28d8fa71b234255e6d02adca2fccad37a1c05d1ea0a4c2. Réajustements temporaires exclusivement dans la référence et jamais sauvegardés en production ; aucun choix méthodologique ajusté sur 2023. Pas de validation externe prétendue, aucun modèle/prédiction ni classe/table métier M02-03 anticipé.
- Critères M02-02 satisfaits : rapport, douze diagnostics, graphes, effectifs, traçabilité et anomalies/limites expliquées. Statut VALIDE technique avec réserves, attente approbation utilisateur ; absence de certification des queues, pas de blocage de livraison de cette étape. Jalon M02 NON_ATTEINT, 2/4 tâches. MVP 10/28 (35,71 %), V1 0/19 (0 %).
- Prochaine action exacte : attendre validation explicite de M02-02, puis M02-03 — générer la table mensuelle. Aucun commit ni push exécuté ; publication réservée à l'utilisateur à la clôture de la phase.

### Entrée 013 — 18/12/2026 — M02-03 table mensuelle finale
- Autorisation : M02-02 approuvée avec réserves scientifiques ; M02-03 seule autorisée. Lecture des instructions/roadmap/registre et des sorties existantes, état Git et dépendances inspectés en lecture seule. M02-03 passée EN_COURS avant implémentation ; aucune suite ni ajustement Gamma antérieur relancé.
- Créés : src/aquamind/features/drought.py, tests/test_drought.py, docs/m02_03_checks.md. Modifiés : docs/data_contracts.md (version 2, premier schéma de table finale), docs/spi3_method.md, README.md, INTERVIEW_PREPARATION.md et PROGRESS.md. Sorties locales créées : data/processed/drought_monthly.csv et drought_monthly.metadata.json. Aucun changement des modules SPI/validation existants, données d'entrée, rapports/calibration antérieurs ni dépendances.
- Fonctions livrées : classify_spi (sept classes non arrondies, seuils continus WMO), build_drought_monthly (transform uniquement, flags séparés), read_drought_monthly (nulls et booléens trois états) et run_drought_monthly (export/checksums/sidecar). Source primaire WMO tableau 1 consultée pour les seuils ; pas de téléchargement de nouvelles observations. Indicateur mensuel is_drought = SPI ≤ −1, sans segmentation d'événements.
- Commandes exécutées dans .venv : `python -m pytest -q tests/test_drought.py` : résultat final 4 passed in 4.87s après ajout du cas de calibration indisponible et priorité missing. Bornes/seuils, nulls, trou calendaire, propagation du jour revu aux trois fenêtres, invariance des scores/entrées/calibration, hors plage conservé et aller-retour CSV. Fixtures fictives isolées. Réexécution justifiée par finalisation du nouveau cas manquant ; aucune ancienne suite M01/M02-01/02 relancée.
- `python -X utf8 -m aquamind.features.drought` puis contrôle de l'export : PASS, CSV relu/comparé, hashes des cinq entrées contrôlés avant/après, scores/pluies/cumuls identiques à la trace M02-01. Contrôles complémentaires de la table réelle : clés uniques/mois ordonnés, labels et booléens nulls sur SPI absent, seuil correct, trois mois valides par score fini et flags associés au statut suspect. Regénération finale à contenu CSV identique ; dernier metadata UTC 2026-12-18T21:55:20.668783+00:00.
- Version locale drought-monthly-v1-a5a58802b94cf6d2 ; SHA-256 CSV 6a5002244a660a14fb3cfe8e075d0fc46c1c75504783a9ed6cb3543879c29259. Sidecar : schéma/politique, règles/classes, sources/checksums/licences connues ou inconnues, calibration, unités, réserves et effectifs. CSV retenu sans Parquet ni bibliothèque supplémentaire ; sorties générées exclues de Git conformément aux règles existantes, identifiables/reproductibles par code et empreintes.
- Résultats : 528 mois janvier 1981–décembre 2024, une maille Marrakech, 526 scores finis, 1981-01/02 manquants attendus. Classes : 10 extremely_dry, 24 severely_dry, 43 moderately_dry, 349 near_normal, 53 moderately_wet, 25 very_wet, 22 extremely_wet, 2 null. 77 mois au seuil de sécheresse, pas 77 épisodes indépendants ni 528 exemples ML utilisables après retards/splits.
- Qualité : 407 ok, 119 suspect, 2 missing. 35 observations nécessitent confirmation indépendante (union |SPI|≥2, cumul hors plage de référence du même mois final, événement revu dans la fenêtre). 16 cumuls hors plage ; 88 avertissements calendaires de calibration février/mars dont février 1981 manquant. Causes se recouvrant, pas d'addition des comptes. Le jour 27/06/2023 signale les fenêtres juin/juillet/août 2023 ; il s'agit d'annotation rétrospective sans usage comme feature ni filtre d'évaluation.
- Calibration 1981–2010 inchangée spi3-gamma-mle-v1-3b63d37eead02c1e ; extrema conservés −2.940830246756002 en janvier 1995 (extremely_dry) et +5.320032905874615 en août 2023 (extremely_wet), tous deux suspect/confirmation requise. Aucun refit ni écrêtage/suppression ajouté. Réserves M02-02 maintenues : queues incertaines, pas de corroboration indépendante, ok/absence de flag ne certifiant pas les observations. Pas de classe assimilée à une pénurie ou au remplissage des barrages.
- Critères M02-03 satisfaits : table finale, règles explicites, qualité et métadonnées versionnées/checksummées, valeurs/labels vérifiés, NaN non masqués, calibration conservée. VALIDE technique, attente approbation utilisateur. MVP 11/28 (39,29 %), V1 0/19 (0 %). Jalon M02 NON_ATTEINT, 3/4 tâches ; aucun blocage de cette livraison. M02-04 non commencée et aucun modèle anticipé.
- Prochaine action exacte : attendre validation explicite de M02-03, puis M02-04 — tester et figer. Aucun commit ni push, aucune commande Git modificatrice exécutée.

### Entrée 014 — 18/12/2026 — M02-04 gel et point d'arrêt de phase
- Autorisation : M02-03 approuvée avec réserves ; M02-04 seule autorisée, vérifications essentielles et préparation du commit/push manuels demandées. Instructions/roadmap/registre/README, code, tests et dépendances existants inspectés ; M02-04 EN_COURS avant travail. Git lu sans mutation : master, origin vers dépôt utilisateur, HEAD M01 5c7e20f49a8098939e4ce328a85792c0c94b4f6b ; pas de synchronisation distante.
- Créés : scripts/verify_spi_release.py, docs/m02_freeze_manifest.json, docs/m02_04_checks.md, docs/m02_release_plan.md, docs/m02_commit_message.txt, docs/m02_commit_files.txt. Modifiés à cette étape : README.md, PROGRESS.md, INTERVIEW_PREPARATION.md. Les modules/test SPI précédents, données/calibration/anciens rapports restent inchangés ; aucune dépendance ajoutée.
- Commande réelle `.venv\Scripts\python.exe -X utf8 scripts/verify_spi_release.py --freeze --tests` : PASS. Log artifacts/reports/spi3/release/20261218T221325728760Z.json et preuves dans le manifeste. Les trois nœuds sélectionnés donnent quatre cas pytest (test analytique paramétré deux fois) : 4 passed in 2.28s. Contrôles rolling/trou/couverture, Gamma analytique avec masse zéro et propagation des manquants/calibration indisponible. Pas de suite complète, nouveaux tests miroirs, ingestion, EDA, bootstrap ni installation répétés ; résultats historiques M02-01/02/03 conservés distinctement.
- Contrôles d'intégration réels : hash des cinq entrées M02-03, contenu et octets CSV régénérés en mémoire identiques, calendrier 528 mois unique/complet, cumul arrière réel à 1e-10 mm, 526 scores finis, seuil ≤−1, deux premiers cumuls/SPI/classes/booléens null, trois mois valides par SPI. Aucun export mensuel ni calibration réécrit.
- Scénarios adverses strictement fictifs/en mémoire : remplacer toute pluie post-2010 par 1e9 mm laisse le fit exactement égal à la calibration sauvegardée ; remplacer les pluies après décembre 2021 laisse tous les SPI précédents identiques au préfixe historique. Calibration contrôlée inchangée octet par octet. Cela valide la frontière temporelle M02, pas les futures features/splits ni la disponibilité opérationnelle M03.
- Justification qualité : 88 avertissements calendaires février/mars, dont février 1981 missing ; 87 sur SPI finis. 35 confirmations requises ; trois intersections en mars 1996, mars 2000, février 2019. Partition exclusive : 84 calibration seule, 32 confirmation seule, 3 communes = 119 suspectes. Critères de confirmation se recouvrant : 32 extrêmes |SPI|≥2, 16 hors plage, 3 fenêtres du jour revu. Détail par ligne dans artifacts/reports/spi3/release/quality_review.csv. 407 ok et 2 missing ; aucun flag interprété comme vérité indépendante ou exclusion ML.
- Gel M02-SPI3-v1 : manifeste des empreintes code/config/requirements/tests et artefacts locaux requis, versions runtime, identifiants et preuve pytest. Sources normalisées LF, données en octets exacts, sidecar logique sans seul timestamp de génération. Le vérificateur refuse un manifeste différent sans le remplacer ; aucune protection OS ni publication de données prétendue. Préserver ensemble les artefacts locaux horodatés pour retrouver l'identifiant exact ; les changements demandent revue explicite.
- Dataset inchangé drought-monthly-v1-a5a58802b94cf6d2, SHA-256 6a5002244a660a14fb3cfe8e075d0fc46c1c75504783a9ed6cb3543879c29259. Calibration spi3-gamma-mle-v1-3b63d37eead02c1e, 1981–2010 ; extrêmes janvier 1995 −2.940830246756002 et août 2023 +5.320032905874615 conservés. Les réserves de queues/29–30 saisons, février/mars et absence de confirmation indépendante sont maintenues ; pas de rareté ou probabilité validée prétendue.
- Livrables pour M03 identifiés : table/sidecar, calibration, diagnostics et provenance figés ; cible prévue SPI-3(t+1), splits par date cible 2011–2018 / 2019–2021 / 2022–2024 inchangés. Aucun dataset supervisé, retard, modèle, performance ou activité M03 commencé. Flags et notes rétrospectifs exclus des features et de tout filtrage automatique des cibles difficiles.
- Critères M02-04 et jalon satisfaits techniquement : quatre tâches M02, M01 approuvée, preuves reproductibles archivées. Statut VALIDE technique ; M02 GO avec réserves, clôture utilisateur en attente. MVP 12/28 (42,86 %), V1 0/19 (0 %). Aucun blocage de livraison du calcul ; MVP global non achevé.
- Publication préparée : 20 fichiers candidats listés explicitement, message anglais feat: implement and validate the frozen SPI-3 monthly dataset, commandes pour master/origin dans docs/m02_release_plan.md. Données/inputs/artifacts/venv exclus. Aucune opération Git modificatrice, aucun commit ni push exécuté ; dernière publication confirmée reste M01.
- Vérification du manifeste existant réellement exécutée sans pytest : `python -X utf8 scripts/verify_spi_release.py` PASS, log artifacts/reports/spi3/release/20261218T221710794859Z.json. Contrôles de préparation : liste des 20 candidats exactement égale aux fichiers modifiés/non suivis, exclusions données/artefacts/env/inputs confirmées par git check-ignore, recherche ciblée de signatures de secrets sans correspondance ; git diff --check sans erreur d'espacement sur modifications suivies. Aucun ajout à l'index effectué.
- Prochaine action exacte : attendre validation de clôture M02, puis confirmation de réussite du commit ET du push manuels et hash ; enregistrer ensuite seulement la publication. M03-01 — créer le dataset supervisé — uniquement sur autorisation utilisateur explicite.

### Entrée 015 — 19/12/2026 — clôture approuvée et tentative de publication M02
- L'utilisateur approuve la clôture M02 avec réserves et autorise explicitement l'agent à vérifier, committer et pousser cette publication ; demande ensuite de continuer la même opération. Autorisation ponctuelle consignée, sans modification de la règle générale Git dans AGENTS.md ni autorisation de M03.
- Vérifications prépublication réellement effectuées : manifeste existant PASS, log artifacts/reports/spi3/release/20261218T222229054463Z.json (horodatage réel du processus, antérieur à la date client courante) ; pytest non relancé. Les 20 fichiers candidats correspondent aux modifications/non-suivis ; recherche ciblée de signatures de secrets sans correspondance ; git diff --check sans erreur d'espacement. Branche master, distant origin fourni, HEAD local M01 5c7e20f49a8098939e4ce328a85792c0c94b4f6b.
- Tentative réelle `git add --pathspec-from-file=docs/m02_commit_files.txt` : échec, code 1, impossibilité de créer .git/index.lock : Permission denied. Le profil d'environnement réserve .git à la lecture ; aucune élévation disponible, aucun contournement tenté. Aucun fichier indexé par cette tentative, aucun commit créé, aucun push exécuté.
- PROGRESS et README actualisés pour distinguer clôture approuvée et publication non réalisée ; plan manuel actualisé. Les livrables SPI gelés restent inchangés, ainsi que les réserves et compteurs : MVP 12/28 (42,86 %), V1 0/19 ; M02 GO approuvé. Le blocage concerne uniquement la publication par l'agent, pas la validité de M02.
- Prochaine action exacte : exécuter les commandes de docs/m02_release_plan.md dans le terminal VS Code, puis confirmer commit ET push et communiquer le hash. Aucun résultat de publication M02 n'est annoncé ; M03 reste non commencée et non autorisée.

### Entrée 016 — 19/12/2026 — publication M02 confirmée et M03-01 dataset supervisé
- L'utilisateur confirme commit ET push M02 réussis sur master, hash fourni 416205d1591922aed7cddb0f48636a515ec7e139 et dossier propre ; valide définitivement M02 et autorise M03-01 uniquement. HEAD local identique et git status initial vide vérifiés en lecture seule ; succès distant enregistré selon sa confirmation, sans réseau Git. PROGRESS et README actualisés, ancienne tentative bloquée conservée comme historique.
- Instructions/roadmap/registre/README, contrats, dépendances, manifeste et données M02 inspectés ; M03-01 EN_COURS avant implémentation. Conflit de disponibilité clarifié avec l'utilisateur : accord explicite pour coupure théorique fin de mois dans un backtest rétrospectif, actual_issue_date inconnue et aucune prévision opérationnelle revendiquée. Clarification datée ajoutée dans ROADMAP et contrats, sans modifier les périodes ni le seuil scientifique.
- Créés : src/aquamind/features/supervised.py, tests/test_supervised.py, docs/m03_01_checks.md et docs/m03_01_dataset_manifest.json. Modifiés : README.md, ROADMAP.md, docs/data_contracts.md, INTERVIEW_PREPARATION.md et PROGRESS.md. Pas de dépendance ajoutée ni changement des fichiers/code/config/calibration gelés M02.
- Fonctions livrées : calendar_input (calendrier réindexé avant shifts), fit_rain_reference (moyennes par mois sur 1981–2010 seulement), build_supervised (X à t et y à t+1), validate_temporal_rows (coupure nominale), export_unchanged (refus de changements silencieux), prepare_supervised (intégrité M02, exports et scellés). Dix features explicites : SPI et pluie t/t−1/t−2, cumul à t, anomalie de pluie, sinus/cosinus du mois cible. Aucune pluie future, note/flag de revue ou outcome cible dans X.
- Commande réelle `.venv\Scripts\python.exe -m pytest -q tests/test_supervised.py` : 5 passed in 3.91s. Fixtures SCÉNARIO FICTIF isolées : alignement/frontières/sélection X, invariance aux modifications futures et flags, mois absent/manquants non imputés, dates/doublons invalides, protection des exports scellés. Aucun ancien test M02 ni bootstrap/ingestion/EDA relancé.
- Exécution réelle `.venv\Scripts\python.exe -X utf8 -m aquamind.features.supervised --retrospective` : PASS. Fichiers data/processed/supervised_monthly.csv, supervised_train.csv, supervised_validation.csv, supervised_test.csv ; artifacts/reports/supervised/candidate_audit.csv, rain_reference.csv, summary.json et dataset_manifest.json. Copie versionable des métadonnées de gel dans docs/m03_01_dataset_manifest.json. Données générées toujours exclues de Git.
- Résultats : 168 paires complètes dans les périodes configurées, sans exclusion qualité. Train 96 cibles janvier 2011–décembre 2018, features décembre 2010–novembre 2018 ; validation 36 cibles janvier 2019–décembre 2021, features décembre 2018–novembre 2021 ; test 36 cibles janvier 2022–décembre 2024, features décembre 2021–novembre 2024. Splits disjoints par date cible, aucun split aléatoire, référence utilisée comme contexte/climatologie seulement.
- Audit : 528 mois d'entrée, 360 candidats hors périodes cibles (359 cibles historiques et janvier 2025 non observé). Quatre anciens contextes avec X manquant, deux cibles absentes février 1981/janvier 2025 ; motifs se recouvrant, aucune de ces absences dans les 168 cibles retenues. Les missing restent null, jamais assimilés à une classe normale ou à une pluie nulle. Moyennes saisonnières sur 30 mois valides chacune dans 1981–2010.
- Nouvelle génération réelle via prepare_supervised : mêmes fichiers et manifestes, sans écrasement ; relecture X/y, clés uniques et cibles disjointes, X/y finis, feature_max_date ≤ nominal_issue_date < target_month et dates réelles d'émission absentes : PASS. Le +5.320032905874615 d'août 2023 reste une cible du test ; le minimum janvier 1995 demeure dans M02 et sort des cibles ML pour sa date, pas pour qualité. Source M02 inchangée SHA-256 6a5002244a660a14fb3cfe8e075d0fc46c1c75504783a9ed6cb3543879c29259.
- Version supervisée supervised-spi3-v1-d3f4efae90e800f3 ; SHA-256 global 67b8864f03d78bf402d695c9a8a688feff8924b3bec31594ed7c24bb2b564a9a ; test 787e546d8e3e5a22ac752f3ed67286da69286491331a93d802ee510a89a23c9d. Dernier summary UTC 2026-12-19T19:56:00.155573+00:00. Le scellé fixe recette/code/features/contenu avant réglage, sans prétendre contrôler l'accès aux labels test.
- Limites : 96 exemples train, fenêtres SPI dépendantes et variables de cumul/retards corrélées ; réserves scientifiques M02 inchangées. Dates de disponibilité réelle inconnues, seulement chronologie nominale du backtest approuvé. Aucun scaler/imputeur ML ajusté, modèle, score, tuning, comparaison de baseline ou décision sur test réalisé ; M03-02/03/04 non commencées.
- Critères M03-01 satisfaits sous la clarification rétrospective approuvée, statut VALIDE technique en attente d'approbation de l'étape. MVP 13/28 (46,43 %), V1 0/19 (0 %). Jalon M03 NON_ATTEINT, 1/4 tâches. Publication M02 enregistrée comme réussie, aucun nouveau commit/push ni mutation Git exécuté.
- Prochaine action exacte : attendre validation explicite de M03-01, puis M03-02 — entraîner les baselines et candidats. Ne pas démarrer cette étape avant autorisation.

### Entrée 017 — 19/12/2026 — M03-02 baselines et Ridge, validation seule
- Autorisation : M03-01 approuvée ; uniquement M03-02 demandée, avec persistance obligatoire, modèles simples et maîtrise du surapprentissage, test scellé conservé. Documentation/registre/contrats/configurations, dépendances et état Git inspectés ; changements M03-01 existants préservés. M03-02 EN_COURS avant code. Aucune mutation Git, installation ou nouveau service.
- Créés : configs/training.json, src/aquamind/models/selection.py, tests/test_model_selection.py, docs/m03_02_checks.md et docs/m03_02_selection.json. Modifiés : docstring de src/aquamind/models/__init__.py, README.md, INTERVIEW_PREPARATION.md et PROGRESS.md. Aucune modification du dataset supervisé, code de features ou scellés M02/M03-01.
- Protocole fixé avant comparaison réelle : persistance SPI(t+1)=SPI(t), climatologie des cibles train par mois (8 cibles/moyenne), puis Ridge sur les dix features prédéfinies avec alpha 1,10,100. Pipeline StandardScaler train seul + Ridge SVD déterministe, intercept ; cible en unités SPI. Pas d'imputation, nouveau choix de features, forêt/boosting, grande recherche, split aléatoire ou validation croisée additionnelle. MAE validation principale, RMSE complémentaire et départage explicite ; baseline conservable si meilleure. Seed null car aucune étape aléatoire ; scikit-learn 1.9.1 testé, aucune dépendance changée.
- Fonctions réutilisables : persistence, fit_monthly_climatology, predict_climatology, make_ridge, regression_scores, select_candidate, compare_candidates, read_development_split, run_selection. Documentation primaire scikit-learn consultée en lecture pour Ridge/pipelines, liens et distinction version installée/documentation stable consignés dans le rapport.
- Commande réelle `.venv\Scripts\python.exe -m pytest -q tests/test_model_selection.py` : 5 passed in 8.66s. Fixtures SCÉNARIO FICTIF isolées : baselines, MAE/RMSE analytiques, invariance des paramètres/scaler à la mutation validation, choix honnête d'une baseline/départage, runner complet avec test sentinelle volontairement non CSV. Lecture de test refusée et seuls train/validation parsés ; octets sentinelle intacts. Aucune ancienne suite M03-01/M02 relancée.
- Exécution réelle `.venv\Scripts\python.exe -X utf8 -m aquamind.models.selection` : PASS ; 96 cibles train 2011–2018, mêmes 36 cibles validation 2019–2021 pour cinq candidats. Hash test contrôlé avant/après sans parser X/y et sans prédiction ni métrique test. Aucune table globale supervisée chargée. Transformations et modèles ajustés uniquement sur train, pas d'exclusion qualité.
- Résultats validation MAE/RMSE : persistance 0.9798243684840907 / 1.238290953924165 ; climatologie train 1.0212979174149024 / 1.320394388130633 ; Ridge alpha=1 0.7242108886945748 / 0.9479721788499369 ; alpha=10 0.7243570372538236 / 0.9512996069225335 ; alpha=100 0.7763100681426123 / 1.0373129535848702. Meilleure baseline persistance ; candidat retenu pour évaluation ultérieure Ridge alpha=1, baisse MAE validation de 26.0877 %. Alpha=10 quasi équivalent (écart 0.000146), aucun essai supplémentaire après résultats.
- Limites : train MAE du candidat 0.5637005618354805 contre validation 0.7242108886945748, optimisme/périodes différents possibles ; aucun surapprentissage déclaré éliminé. Validation de 36 mois utilisée pour sélectionner trois pénalités, peu d'années indépendantes et fenêtres dépendantes ; pas de supériorité statistique, probabilité ou intervalle validé. Disponibilité rétrospective théorique et réserves scientifiques M02 conservées.
- Sorties locales artifacts/reports/model_selection/ : candidate_metrics.csv, validation_predictions.csv (180 lignes, 5×36 mêmes dates), fit_diagnostics.json (moyennes train/scalers/coefs), validation_predictions.html avec bundle Plotly local et summary.json. Aucun estimateur de production sérialisé ni contrat d'inférence anticipé ; M03-04 reste à faire.
- Décision versionnée docs/m03_02_selection.json : hashes protocole/code/dataset, features, paramètres et métriques de validation, candidat sélectionné et compte d'évaluation test égal à zéro. Protocole de prochaine étape : reproduire fit train seul, pas de refit train+validation ; évaluation finale et baselines seulement après autorisation M03-03. Test SHA-256 inchangé 787e546d8e3e5a22ac752f3ed67286da69286491331a93d802ee510a89a23c9d.
- Réexécution réelle : décision et métriques identiques ; 36 dates uniques égales par modèle et prédictions finies, scalers voyant 96 lignes, hash test constant, structure HTML/JS hors réseau PASS. Dernier summary UTC 2026-12-19T22:40:05.256211+00:00. Aucune inspection visuelle manuelle prétendue.
- Critères M03-02 satisfaits : fits simples/reproductibles, standardisation train seule, comparatif mêmes dates, choix validation explicite et test non utilisé pour réglage. VALIDE technique en attente approbation utilisateur. MVP 14/28 (50 %), V1 0/19 (0 %). Jalon M03 NON_ATTEINT, 2/4 tâches ; M03-03/04 non commencées. Dernière publication confirmée M02 inchangée, aucun commit/push exécuté.
- Prochaine action exacte : attendre validation explicite de M03-02, puis M03-03 — évaluer le candidat retenu et les baselines sur test selon le protocole figé. Ne pas commencer cette tâche avant autorisation.

### Entrée 018 — 19/12/2026 — M03-03 évaluation finale et diagnostics
- Autorisation : M03-02 approuvée ; M03-03 seule autorisée, Ridge alpha=1 figé et deux baselines, sans optimisation test, analyses biais/sécheresses/extrêmes/observations suspectes. Documentation, données, décisions/configurations figées, dépendances et état Git inspectés ; changements précédents non commités préservés. M03-03 EN_COURS avant travail. Aucun Git modificatif, nouveau package, donnée source ou tâche M03-04.
- Créés : configs/evaluation.json, src/aquamind/models/evaluation.py, tests/test_final_evaluation.py, docs/m03_03_checks.md et docs/m03_03_test_result.json. Modifiés : README.md, INTERVIEW_PREPARATION.md et PROGRESS.md. Décision M03-02, code de sélection/features, configuration d'entraînement, splits/scellés M03-01, calibration et données M02 inchangés.
- Protocole fixé avant parsing du test : biais prévision−observation, seuil sec ≤−1, extrêmes |SPI|≥2, saisons DJF/MAM/JJA/SON, diagnostics qualité ajoutés après prévisions, métriques principales sur toutes les 36 cibles. Aucun refit train+validation, recherche alpha, seuil réglé, imputation ou exclusion. Pas d'intervalle/probabilité validé inventé ; incertitude via erreurs/diagnostics/effectifs et limites de dépendance/3 années.
- Fonctions livrées : diagnostic_scores (MAE/RMSE/biais et confusion/rappel/précision/F1 avec indéfinis), predict_frozen_models (train seul), annotate_quality (post-hoc), cached_predictions (création unique/refus changement), analyze_predictions, evaluation_figures et run_evaluation. Documentation primaire scikit-learn consultée pour définitions et conventions, sources liées dans le rapport. Runtime scikit-learn 1.9.1 vérifié, aucun changement de version.
- Tests réels `.venv\Scripts\python.exe -m pytest -q tests/test_final_evaluation.py` : 5 passed in 4.50s. Fixtures SCÉNARIO FICTIF isolées : métriques/confusion/biais connus, indéfinis/groupes vides, cache évalué une fois et modifications refusées, prédictions indépendantes des labels test, flags post-hoc et partitions d'erreur. Aucune ancienne suite M03/M02, aucun ETL ou bootstrap relancé.
- Commande réelle `.venv\Scripts\python.exe -X utf8 -m aquamind.models.evaluation --evaluate` : PASS. Première évaluation UTC 2026-12-19T23:04:47.789428+00:00 ; train 96 mois 2011–2018 seul, test 36 mois 2022–2024. Reçu/cache avant analyse sous artifacts/reports/final_evaluation/, compteur égal à un et SHA-256 prédictions 4bf0dea1c2c31c4cee79a4e217e40a5b446661a1fbfbe6573ca95cbe67124bf4. Le test conserve son hash 787e546d8e3e5a22ac752f3ed67286da69286491331a93d802ee510a89a23c9d. Aucune valeur/classe/ligne modifiée ou masquée.
- Résultats test MAE/RMSE/biais : persistance 0.9645702720672893 / 1.3451558069137999 / −0.011231259097324106 ; climatologie train 1.075952667784902 / 1.4609136733187897 / +0.3022884496607446 ; Ridge alpha=1 0.6449163679791436 / 0.8504545941171341 / +0.11428904939510752. Baisse MAE vs persistance 33.1395 %. Ridge gagne contre les deux baselines, recommandation continue pour M03-04 ; pas une validation opérationnelle ni d'alerte sécheresse autonome.
- Sécheresse : 8 mois secs. Ridge TP2/FN6/FP0/TN28, rappel 0.25, précision 1 sur deux alertes seulement, F1 0.40 ; persistance TP2/FN6/FP6/TN22, rappel/précision/F1 0.25 ; climatologie aucune alerte, rappel/F1 zéro, précision indéfinie conservée null. Deux détections Ridge janvier/février 2024 ; six mois secs manqués. Sur mois secs Ridge MAE 0.831339 et biais +0.770702 : sévérité sous-estimée malgré amélioration globale.
- Extrêmes test conservés : juillet 2023 +3.890598 → Ridge +2.660397, août 2023 +5.320033 → +2.870976, janvier 2024 −2.683543 → −1.398029. Persistance meilleure sur août 2023 et janvier 2024, et légèrement sur les deux extrêmes humides en MAE moyenne. Septembre 2023 observé +0.068550, persistance +5.320033, Ridge +1.357652 : ce mois représente 42.34 % de la SSE persistance et 34.43 % de la réduction totale de SAE Ridge/persistance. Août représente 23.04 % de la SSE Ridge. Décompositions sans suppression ni recalage, extrêmes non confirmés indépendamment et queues Gamma incertaines toujours signalés.
- Qualité : dans le test, 11 cibles suspectes (sur 119 dans l'historique complet) vs 25 ok ; cinq confirmations (sur 35 historiques), sous-ensemble. Ridge MAE suspectes 0.979317 vs ok 0.497780 ; part SSE suspectes 60.41 %, confirmations 54.93 %, fenêtres juin–août 2023 42.07 %. Contexte d'entrée avec au moins un SPI t/t−1/t−2 suspect sur 19 lignes, MAE 0.820731 vs 0.448417 sur les 17 autres. Groupes chevauchants, associations et contributions descriptives seulement, aucune causalité mauvaise-donnée→erreur prétendue. Septembre illustre cible ok mais contexte suspect.
- Saisons Ridge (9 mois chacune) MAE/biais : DJF 0.604530/+0.440009 ; MAM 0.447390/+0.118115 ; JJA 0.867588/−0.394762 ; SON 0.660158/+0.293794. Petits effectifs et été dominé par 2023 ; pas de classement saisonnier universel ni supériorité statistique revendiquée. Disponibilité réelle NASA inconnue et coupure nominale approuvée maintenue.
- Sorties locales : evaluation_receipt.json, test_predictions.csv (108 lignes), test_metrics.csv, group_metrics.csv, error_ledger.csv, extreme_cases.csv, largest_ridge_errors.csv, summary.json ; quatre figures HTML hors réseau et index (chronologie/résidus, observé/prévu, confusion à échelle commune, contributions qualité). Résultat et reçu versionnés dans docs/m03_03_test_result.json, sans valeurs d'observation embarquées en série.
- Rejeu réel des rapports avec fitter désactivé et lecture CSV limitée au cache : PASS, aucun nouveau fit ni parsing du test, compteur un et hash inchangés. Dernier report UTC 2026-12-19T23:07:25.923039+00:00. Seule correction après première évaluation : échelle couleur commune et ordre des lignes des matrices, sans changement des scores/prédictions. Une commande exploratoire de lecture s'est bloquée sans sortie, arrêtée/remplacée par lecture CSV native, sans réévaluation. Aucune inspection visuelle manuelle prétendue.
- Critères M03-03 satisfaits : évaluation finale tracée, mêmes dates, erreurs globales/classification/saisons, effets descriptifs des signalements et limites/incertitude documentés honnêtement. Statut VALIDE technique en attente d'approbation ; MVP 15/28 (53,57 %), V1 0/19 (0 %). Jalon M03 NON_ATTEINT, 3/4 tâches. Aucune sérialisation de production, fonction d'inférence ni table forecast M03-04 anticipée ; aucune publication Git nouvelle.
- Contrôle final structurel réellement exécuté : checksum/compteur du cache, quatre exports Plotly/liens index et bundle JavaScript local PASS ; aucun nouveau parsing test ni fit. git diff --check sans erreur d'espacement sur les modifications suivies.
- Prochaine action exacte : attendre validation explicite de M03-03, puis M03-04 — sérialisation et interface d'inférence avec qualité, fraîcheur et faiblesse de rappel explicites. Ne pas commencer cette tâche avant autorisation.

### Entrée 019 — 19/12/2026 — M03-04 et clôture technique M03
- Autorisation : M03-03 approuvée avec réserves scientifiques ; terminer M03-04 sans réentraînement ni optimisation test. Instructions, roadmap, progression, dépendances et preuves existantes inspectées ; M03-04 EN_COURS avant implémentation. Aucun ancien travail écrasé, aucun package installé, aucune mutation Git ni démarrage M04.
- AGENTS actualisé selon la nouvelle décision utilisateur : exécuter séquentiellement et autonomement les tâches d'un jalon autorisé ; conserver documentation technique complète par tâche, préparation entretien, tests pertinents, rigueur scientifique, reproductibilité et communication concise. Les anciennes validations obligatoires par tâche sont remplacées ; restrictions explicites de périmètre prioritaires, validation manuelle et commit/push manuels en fin de jalon, autorisation distincte pour le suivant. README harmonisé.
- Livré : src/aquamind/models/inference.py (package_model, load_model, predict, export_forecast), configs/frozen_model.json, scripts/verify_model_release.py, tests/test_inference.py, docs/m03_04_checks.md, docs/m03_04_release.json, docs/model_card.md, docs/m03_release_plan.md et fichiers message/liste de commit. Contrats, ROADMAP, README, INTERVIEW_PREPARATION et PROGRESS actualisés. .gitattributes ciblé conserve les fins de ligne des JSON dont les hashes bruts sont déjà enregistrés ; aucune modification du contenu gelé M02.
- Méthode : copie des statistiques StandardScaler et coefficients/intercept Ridge alpha=1 archivés en M03-02, train seul de 96 cibles 2011–2018. JSON portable et inspectable, version ridge-spi3-v1-3f7de4725c538d6d, features/référence/calibration/provenance explicites. Aucun estimateur construit, fit, refit train+validation, tuning, seuil modifié ou évaluation test supplémentaire. predict valide X numérique fini et calendrier nominal, signale explicitement les entrées indisponibles, sans imputation ni clipping.
- Commande réelle `.venv\Scripts\python.exe -m pytest -q tests/test_inference.py` : 5 passed in 3.18s. Fixtures fictives isolées : équivalence analytique/relecture JSON/ordre explicite, manquants/nonfinis/types, calendrier/horizon/grille/émission/clé, altération du modèle/échelle, absence de clipping ou mutation des paramètres. Les 15 tests précédents M03 sont conservés comme preuves, pas relancés ; total historique 20 tests ciblés sur la phase.
- Commande réelle `.venv\Scripts\python.exe -X utf8 scripts/verify_model_release.py` : PASS. Ridge.fit et StandardScaler.fit désactivés ; parsing des CSV supervisés train/test/global interdit. Relecture du JSON identique dans configs et artifacts/models ; 36 prédictions de validation reproduites exactement (écart maximal 0.0). Contrôle renforcé du reçu local contre le résultat versionné et des hashes test/calibration contre leurs références après ajout des garde-fous ; aucun nouvel entraînement ni score test.
- Table data/processed/forecast.csv : 36 prédictions Ridge archivées copiées exactement, horizon un mois, modèles/dataset/calibration tracés, observations et flags post-hoc conservés. issue_date réelle vide, nominal_issue_date théorique, kind=retrospective_prediction, disponibilité inconnue et operational_validation=false. Contrat rétrospectif explicitement documenté ; aucune émission réelle inventée. SHA-256 forecast 78adb107c174848ddd58cc3741c132ece8597a4f6516cee1d3dae7e508d34701.
- Test évalué toujours une seule fois ; cache SHA-256 4bf0dea1c2c31c4cee79a4e217e40a5b446661a1fbfbe6573ca95cbe67124bf4, test supervisé 787e546d8e3e5a22ac752f3ed67286da69286491331a93d802ee510a89a23c9d, calibration 2c31076eabca532cad28d8fa71b234255e6d02adca2fccad37a1c05d1ea0a4c2 inchangés. Fichiers gelés de sélection/résultat/reçu préservés ; empreintes et lectures réellement effectuées dans docs/m03_04_release.json.
- Bilan figé M03 : Ridge MAE/RMSE/biais test 0.644916 / 0.850455 / +0.114289 ; persistance 0.964570 / 1.345156 ; climatologie 1.075953 / 1.460914. Gain MAE 33.1 %, mais rappel sec 2/8, six mois manqués, biais sec +0.770702 et extrêmes atténués. Une date porte 34.4 % du gain absolu ; petits effectifs dépendants, une maille, queues Gamma incertaines et confirmations indépendantes non acquises. Aucune probabilité, couverture d'intervalle ou validation opérationnelle revendiquée. Aucun extrême modifié ni observation supprimée.
- Fraîcheur : dernière observation source 2024-12-31 ; dernière cible archivée 2024-12-01 avec contexte de novembre. Pas de prévision actuelle pour décembre 2026 ni nouvelle observation future inventée. Les caches/données locaux sont nécessaires pour reproduire l'export ; JSON versionné utilisable sans pickle. Environnement neuf non réinstallé et autres OS non testés pendant cette clôture.
- Préparation Git uniquement : branche master et origin connus, liste explicite de 32 chemins, message anglais, commandes manuelles dans docs/m03_release_plan.md. git diff --check sans erreur d'espacement, quatre exclusions attendues confirmées, attributs de fins de ligne vérifiés, recherche bornée de motifs de secrets sans correspondance. Une inspection shell combinée sans sortie a été interrompue et remplacée par des contrôles séparés réussis. Aucun fichier indexé, commit ni push exécuté ; dernière publication confirmée reste M02 et son hash fourni.
- Critères M03-04 satisfaits ; VALIDE technique. MVP 16/28 (57,14 %), V1 0/19 (0 %). Jalon M03 GO technique avec réserves, 4/4 tâches ; clôture utilisateur et publication M03 encore en attente. Dashboard M04 et simulateur M05 non réalisés, projet MVP non achevé.
- Prochaine action exacte : attendre validation explicite de la clôture M03 ; l'utilisateur réalise commit/push selon docs/m03_release_plan.md et confirme réussite et hash. Enregistrer ensuite seulement la publication dans PROGRESS. Ne commencer M04 qu'après autorisation explicite distincte.
- Contrôle documentaire final : la liste des 32 fichiers correspond exactement aux changements Git. Une recherche d'espaces de fin de ligne trop stricte a signalé le saut de ligne Markdown existant de ROADMAP.md ; après prise en compte des deux espaces intentionnels Markdown, contrôle PASS, sans modification de cette mise en forme. Compteurs et preuve de livraison cohérents.

### Entrée 020 — 22/12/2026 — publication M03 enregistrée et jalon M04
- Autorisation : l'utilisateur valide M03 en réponse à la question groupée sur la publication, la clôture et M04. Publication enregistrée : 12492eb6aa2fefe8bb4bdf76cdb10c46dc2ffa25.
- Contrôle préalable : 74 tests existants réussis, vérificateurs projet, SPI et modèle PASS, arbre Git propre.
- Créés : app/streamlit_app.py, .streamlit/config.toml, src/aquamind/dashboard/ (data, figures, views), tests/test_dashboard.py, docs/m04_checks.md, docs/m04_commit_message.txt, docs/m04_commit_files.txt, docs/screenshots/. Modifiés : README.md, INTERVIEW_PREPARATION.md, PROGRESS.md. Aucune dépendance, donnée, calibration ou prédiction modifiée.
- Livré : vue d'ensemble, sécheresse, barrages, qualité/carte/export. Un fichier absent ou modifié produit une erreur explicite sans valeur.
- Tests réels : 7 tests dashboard ; suite complète 81 réussis (30, 24, 20 et 7). Vérificateurs projet et SPI PASS.
- Contrôle visuel : quatre écrans rendus dans Chrome avec hôtes externes bloqués, aucune requête externe ni exception JavaScript. Défauts corrigés : classe SPI tronquée, licence illisible, icône chargée depuis Google, étiquette du seuil sur les barres.
- Limites : Windows et Chrome à 1400 px seulement ; données locales nécessaires ; météo arrêtée au 31/12/2024 ; aucune prévision actuelle.
- Avancement : MVP 20/28 (71,43 %), V1 0/19. Jalon M04 GO technique, 4/4. M05 non commencée ; aucun commit ni push exécuté.
- Prochaine action exacte : attendre la validation de M04 et la confirmation du commit et du push avec le hash, puis une autorisation distincte pour M05-01.

### Entrée 021 — 22/12/2026 — publication M04 enregistrée et jalon M05
- Autorisation : « Oui, démarre M05 ». Publication M04 enregistrée : 60b55ded8e066d58e5618a35325929fb4dfa5f75 (HEAD et référence locale origin/master concordants, distant non interrogé).
- Créés : src/aquamind/scenarios/ (inputs, solver, export), src/aquamind/dashboard/scenario_view.py, configs/demo_scenario.json, scripts/run_scenario.py, trois fichiers de tests, docs/m05_checks.md, message et liste de commit. Modifiés : views.py, figures.py, docs/data_contracts.md, README.md, INTERVIEW_PREPARATION.md, PROGRESS.md.
- Tests réels : suite complète 108 réussis, dont 27 nouveaux cas. scripts/run_scenario.py : référence et optimum à 25 000 m³ de déficit total, pondéré 64 285,71 contre 50 000.
- Défauts corrigés au contrôle visuel : libellés tronqués et colonne de la répartition pondérée hors du tableau.
- Limites : scénarios fictifs, poids choisis par l'utilisateur, une période, pertes et réseau non modélisés ; téléchargements non essayés à la main.
- Avancement : MVP 24/28 (85,71 %), V1 0/19. Jalon M05 GO technique, 4/4. M06 non commencée ; aucun commit ni push exécuté.
- Prochaine action exacte : attendre la validation de M05 et la confirmation du commit et du push avec le hash, puis une autorisation distincte pour M06-01.

### Entrée 022 — 22/12/2026 — publication M05 enregistrée
- L'utilisateur a fourni la sortie de `git push origin master` (60b55de..7d61983) et le hash 7d61983941ab001b3089cd7322d91de8392ef830. Vérification locale en lecture seule : HEAD et origin/master concordants, arbre propre, 18 fichiers identiques à docs/m05_commit_files.txt. La clôture de M05 est considérée comme approuvée par cette publication.
- Aucun test relancé. Avancement inchangé : MVP 24/28 (85,71 %), V1 0/19. M06 non autorisée, non commencée.
- Prochaine action exacte : attendre l'autorisation de M06, puis M06-01.

### Entrée 023 — 22/12/2026 — jalon M06 et clôture technique du MVP
- Travail : recette sur copie vierge avec environnement neuf, audit, documentation finale, captures, plan V1.
- Défaut découvert et résolu : quatre étapes échouaient sur une reconstruction (verify_spi, supervised, evaluation, model_release) à cause d'horodatages couverts par les empreintes. scripts/restore_release_timestamps.py ; aucune valeur ni résultat enregistré modifié. M02/M03 non réouvertes : leurs résultats sont reproduits à l'identique, la limite de reproductibilité était déjà documentée.
- Tests réels : scripts/rebuild_all.py 16 étapes PASS (~88 s), 110 tests ; sans données 104 réussis, 4 ignorés ; cinq écrans sans requête externe ni exception JavaScript.
- Limites : Windows et Python 3.11.0 seulement ; données à fournir ; non rejoué par un tiers ; licence du projet non choisie ; pitch non chronométré.
- Avancement : MVP 28/28 (100 %), V1 0/19. Jalon M06 GO technique ; aucun commit ni push exécuté.
- Prochaine action exacte : validation de M06 par l'utilisateur, commit et push, hash ; V07-01 seulement après autorisation distincte.

### Entrée 024 — 22/12/2026 — MVP validé
- L'utilisateur répond « Valider M06 seulement » : M06 et le MVP sont validés ; V07 n'est pas autorisée.
- Publication constatée en lecture seule : 09a2ec4652d23dccc428cfc4a3094908140f0fff, HEAD et origin/master locaux concordants, fichiers identiques à docs/m06_commit_files.txt. Sortie du push non fournie.
- Aucun test relancé. MVP 28/28, V1 0/19.
- Prochaine action exacte : préparation de la soutenance ; V07-01 sur autorisation explicite.

### Entrée 025 — 24/12/2026 — qualité du dépôt
- Créés : .github/workflows/tests.yml, requirements-dev.txt, docs/history/ (19 fichiers de publication déplacés depuis docs/, et une notice). Modifiés : pyproject.toml, README.md, docs/development_log.md, INTERVIEW_PREPARATION.md, PROGRESS.md. Aucun code applicatif, résultat ou empreinte modifié.
- Tests réels : copie sans données en fins de ligne Windows et environnement neuf : pip check, Ruff sans alerte, 106 tests réussis, 4 ignorés, démo exécutée.
- Non vérifié : exécution réelle sur GitHub (au premier push) ; Linux.
- Avancement inchangé : MVP 28/28, V1 0/19. Aucun commit ni push exécuté.
- Prochaine action exacte : commit et push par l'utilisateur, puis contrôle du résultat de GitHub Actions.

### Entrée 026 — 24/12/2026 — publication et premier test GitHub réussi
- Commit 13ed769307b14b8b8bca6d66ce6a388794d1d365 publié par l'utilisateur ; sa capture de l'onglet Actions montre le workflow « tests » n° 1 réussi sur master. HEAD local concordant, lu sans mutation.
- Aucun test local relancé. Restent facultatifs : licence, démo animée, Docker, puis V07 sur autorisation.

### Entrée 027 — 24/12/2026 — Docker demandé, BLOQUE
- Créés, NON_TESTE : Dockerfile, .dockerignore, compose.yaml (données montées en lecture seule, jamais copiées dans l'image ; port publié sur localhost).
- `docker compose build` : échec à l'installation des dépendances, « read-only file system » ; disque C: à 0 Go libre.
- Deux environnements d'essai de l'agent supprimés du dossier temporaire ; environ 1,4 Go libre ensuite. Aucune image ou donnée Docker de l'utilisateur supprimée.
- Prochaine action : libérer au moins 5 Go sur C:, puis construire et tester l'image. Aucun commit de ces fichiers avant ce test.

### Entrée 028 — 25/12/2026 — autorisation V1, début de V07-01
- « alors fait V1 » : V1 autorisée ; chaque phase garde son point d'arrêt et sa validation. Aucun accès payant ni LLM autorisé par cette demande.
- Vérifié sans téléchargement : hybas_af_lev07_v1c.zip (HydroSHEDS) disponible, 30 225 548 octets. Les deux autres adresses essayées n'ont pas répondu.
- Prochaine action : accord de l'utilisateur pour ce téléchargement et l'ajout de la bibliothèque pyshp, puis V07-01.


### Entrée 029 — 25/12/2026 — V07-01
- Accord « Oui, télécharge » : archive HydroBASINS niveau 7 téléchargée et pyshp installé (requirements-geo.txt, séparé pour ne pas modifier les fichiers gelés).
- Bassin 1070029350 : 9 sous-bassins, 20 344 km² ; 9 mailles retenues, environ 94 % de la surface. Détail et limites : docs/v07_01_checks.md.
- ruff sans alerte, 113 tests, verify_project et verify_spi_release PASS. MVP 28/28, V1 1/19. Jalon V07 NON_ATTEINT.
- Prochaine action : accord pour le téléchargement NASA POWER, puis V07-02.

### Entrée 030 — 25/12/2026 — V07-02
- Accord « Oui, télécharge » : 9 séries NASA POWER (environ 2,8 Mo), 1981–2024.
- Aucun jour ni valeur manquant ; la maille du point MVP reproduit exactement le fichier d'origine. Détail : docs/v07_02_checks.md.
- ruff sans alerte, 116 tests. MVP 28/28, V1 2/19. Jalon V07 NON_ATTEINT.
- Prochaine action : V07-03.

### Entrée 031 — 25/12/2026 — V07-03, V07-04 et point d'arrêt V07
- V07-03 : SPI par maille et modèle du MVP sans réglage ; maille de Marrakech reproduite (MAE 0,645). Ridge : erreur plus faible ; persistance : plus de mois secs détectés (44 contre 24 sur 90, maille exclue). Détail : docs/v07_03_checks.md.
- V07-04 : écran « Mailles du bassin », contrôlé à l'écran. ruff sans alerte, 121 tests.
- Non relancé : scripts/rebuild_all.py (il ne reconstruit pas encore les fichiers V07).
- MVP 28/28, V1 4/19. Jalon V07 GO technique ; aucun commit ni push.
- Prochaine action : validation utilisateur et publication ; phase suivante sur autorisation.

### Entrée 032 — 25/12/2026 — V07 validée
- « Je valide V07 ». Publication non encore confirmée. Aucune phase suivante autorisée.

### Entrée 033 — 25/12/2026 — poursuite V1
- Publication de V07 reportée (« passer »). « continuer V1 » : V09 proposée avant V08, qui dépend d'un compte Copernicus.
- Constat : ni PostgreSQL ni FastAPI installés ; Docker écarté par l'utilisateur. V09-01 en attente ; proposition de réaliser V09-02 d'abord, sur les fichiers préparés.
- Aucun paquet installé.


### Entrée 034 — 25/12/2026 — V09-02
- Accord « Oui, installe » : FastAPI et httpx (requirements-api.txt), sans changer les versions figées.
- API locale en lecture, réalisée avant V09-01 (ordre modifié, justification dans docs/v09_02_checks.md). CI complétée pour installer ces paquets, non encore exécutée sur GitHub.
- ruff sans alerte, 132 tests, endpoints essayés en local. MVP 28/28, V1 5/19. Jalon V09 NON_ATTEINT : V09-01, 03, 04 restent.

### Entrée 035 — 25/12/2026 — publication de V07 constatée
- Commit 675fab4bcb27a9462bf7fe7e5067b10bedb5e6ca présent sur origin/master (lecture seule). Résultat GitHub Actions non vérifié.

### Entrée 036 — 25/12/2026 — V09-01 avec Docker
- Décision de l'utilisateur : base de données avec Docker uniquement, sans installation de PostgreSQL sur Windows. Rien téléchargé ; Docker Desktop arrêté au moment du contrôle.


### Entrée 037 — 25/12/2026 — V09-01
- Accord « Oui, télécharge » : image postgis/postgis:17-3.5 et psycopg. Docker Desktop démarré par l'agent.
- Base locale créée, données chargées deux fois sans doublon, tests d'intégration réussis. Détail : docs/v09_01_checks.md.
- MVP 28/28, V1 6/19. Jalon V09 NON_ATTEINT : V09-03 et V09-04 restent.

### Entrée 038 — 25/12/2026 — V09-03
- « Continue V09-03 » : source fichiers ou base pour l'API, état, journaux, cache ; écran Barrages lisible via l'API.
- Base et fichiers identiques ; appels locaux sous 0,3 s. Détail : docs/v09_03_checks.md.
- MVP 28/28, V1 7/19. Jalon V09 NON_ATTEINT : V09-04 reste.

### Entrée 039 — 26/12/2026 — V09-04 et point d'arrêt V09
- Protections de l'API, sauvegarde/restauration vérifiée, documentation de déploiement local. 152 tests avec la base allumée.
- MVP 28/28, V1 8/19. Jalon V09 GO technique. Aucun commit ni push par l'agent.

### Entrée 040 — 26/12/2026 — V09 validée
- « Je valide V09 ». Aucune phase suivante autorisée.

### Entrée 041 — 26/12/2026 — début de V10
- « Commence V10 ». Recherche documentaire interne et quatre outils contrôlés, sans modèle de langage ni téléchargement.
- V10-02 validée ; V10-01 en cours. MVP 28/28, V1 9/19.

### Entrée 042 — 26/12/2026 — V10 et point d'arrêt
- Accord « Oui, télécharge » : guide OMM (519 165 octets) et LangGraph. Assistant déterministe, écran et POST /api/v1/chat.
- Évaluation 14/15 sur le choix d'outil et l'abstention ; pertinence des passages limitée. Aucune validation d'un LLM.
- 169 tests, 5 ignorés (base arrêtée). MVP 28/28, V1 12/19. Jalon V10 GO technique avec réserves.

### Entrée 043 — 26/12/2026 — V10 validée
- « Je valide V10 ». V08 non autorisée.

### Entrée 044 — 26/12/2026 — début de V08
- « commencer V08 ». Catalogue public Earth Search (AWS Open Data) interrogé sans compte : 13 scènes à moins de 10 % de nuages, août–novembre 2026, secteur Lalla Takerkoust (emprise à vérifier sur image). Rien téléchargé.

### Entrée 045 — 26/12/2026 — V08 et point d'arrêt
- Accord « Oui, télécharge » : rasterio et deux extraits Sentinel-2. Avant cet accord, un `pip install --dry-run` avait déjà téléchargé rasterio dans le cache pip (signalé à l'utilisateur).
- Indices, surfaces d'eau, calculateur FAO-56 et écran. Réserves : écart NDWI/MNDWI en août, pas de référence JRC ni de terrain.
- MVP 28/28, V1 16/19. Jalon V08 GO technique avec réserves.

### Entrée 046 — 26/12/2026 — V08 validée
- « Je valide V08 ». V11 non autorisée.

### Entrée 047 — 26/12/2026 — V11
- « Commence V11 ». Reconstruction, essais de bout en bout et audit.
- Défaut trouvé : test GitHub en échec depuis V09-04 (non détecté aux validations V09, V10, V08). Test corrigé, résultat GitHub à confirmer.
- V1 18/19. V11-03 NON_TESTE.

### Entrée 048 — 26/12/2026 — V1 close techniquement
- Push confirmé (a528b48) ; test GitHub n° 8 réussi, vérifié par l'API publique. V11-03 VALIDE, V1 19/19, avec les réserves de docs/v11_checks.md.

### Entrée 049 — 26/12/2026 — V1 validée
- « Je valide la V1 ». MVP 28/28, V1 19/19, avec les réserves de docs/v11_checks.md.
