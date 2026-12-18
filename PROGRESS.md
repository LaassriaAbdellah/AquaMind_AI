# AquaMind AI — Registre d'avancement

**Initialisation : 18/12/2026.** À maintenir par Codex à chaque tâche ; ne pas effacer les historiques. Il s'agit de l'état du développement **dans ce dossier** : l'audit préalable a été réalisé, mais toutes les tâches d'implémentation et de validation restent à faire.

## Synthèse actuelle

| Indicateur | État actuel |
|---|---|
| Phase active | M00 — entièrement validée par l'utilisateur ; publication en attente |
| Tâche active | Aucune tâche de développement ; premier commit/push autorisés, exécution manuelle requise |
| MVP — tâches validées | 4 / 28 (14,29 %) |
| V1 — tâches validées | 0 / 19 (0 %) |
| Dernier jalon validé | M00 : GO ; validation utilisateur explicite le 18/12/2026 |
| Dernière vérification du code | 18/12/2026 : verify_project PASS (3 contrôles) ; pytest M00-03 réutilisé sans relance |
| Prochaine action | Attendre la confirmation utilisateur du commit et du push manuels, puis consigner leur résultat réel ; attendre une confirmation distincte avant M01-01. |

Statuts tâches : A_FAIRE · EN_COURS · BLOQUE · NON_TESTE · VALIDE. Statuts jalons : NON_ATTEINT · GO · NO_GO. **Pas de VALIDE sans preuve.** Pourcentages par comptage de tâches (pas pourcentage de temps). Actualiser la synthèse après chaque changement de statut.

## Éléments acquis avant le développement

| Élément | Preuve / limitation |
|---|---|
| Cahier des charges | docs/reference/Cahier_des_charges.pdf ; 11 pages |
| Audit météo NASA | inputs/ archive : historique 1981–2024 (16 071 dates) et 2000–2024 (9 132 dates), une maille proche de Marrakech, à contrôler en M00/M01 |
| Audit barrages | Pack : 4 XLSX officiels, CSV 605 lignes ; 5 barrages, 121 dates en 2026, 8 novembre absent |
| Sentinel-2 | Pack : 3 métadonnées de scènes, aucune bande raster |
| Autres couches | Catalogues seulement confirmés ; téléchargement/extraction non vérifiés |
| Code, modèles, dashboard et tests | Socle config/contrat météo et 11 tests réalisés ; modèles et dashboard non réalisés |

## Jalons

| Phase | Objet | Statut | Dépendances | Validation / preuve |
|---|---|---|---|---|
| M00 | Initialisation, contrats et reproductibilité | GO | Aucune | docs/m00_04_checks.md ; 4/4 tâches ; validation utilisateur explicite le 18/12/2026 |
| M01 | Acquisition, pipeline ETL et EDA | NON_ATTEINT | M00 | — |
| M02 | Construction de l'indicateur SPI-3 | NON_ATTEINT | M01 | — |
| M03 | Prévisions, évaluation et artefacts ML | NON_ATTEINT | M02 | — |
| M04 | Dashboard de suivi et prévision | NON_ATTEINT | M01, M02, M03 | — |
| M05 | Simulateur d'allocation | NON_ATTEINT | M01 (contrats), M04 (intégration) | — |
| M06 | Recette et livraison du MVP | NON_ATTEINT | M00–M05 | — |
| V07 | Extension spatiale et acquisition multi-maille | NON_ATTEINT | M06 | — |
| V08 | Télédétection et besoins agricoles | NON_ATTEINT | M06, V07 (géométries), accès données | — |
| V09 | API, persistance et industrialisation | NON_ATTEINT | M06 ; V07/V08 pour leurs endpoints facultatifs | — |
| V10 | Assistant IA et RAG documentaire | NON_ATTEINT | M06, V09, accès LLM si nécessaire | — |
| V11 | Recette complète V1 | NON_ATTEINT | V07–V10 | — |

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
| M01-01 | Extraire et inventorier les données | A_FAIRE | — | — |
| M01-02 | Normaliser météo | A_FAIRE | — | — |
| M01-03 | Normaliser et contrôler barrages | A_FAIRE | — | — |
| M01-04 | Produire EDA et contrôles qualité | A_FAIRE | — | — |

### M02 — Construction de l'indicateur SPI-3

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M02-01 | Implémenter SPI-3 | A_FAIRE | — | — |
| M02-02 | Valider la climatologie | A_FAIRE | — | — |
| M02-03 | Générer la table mensuelle | A_FAIRE | — | — |
| M02-04 | Tester et figer | A_FAIRE | — | — |

### M03 — Prévisions, évaluation et artefacts ML

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M03-01 | Créer dataset supervisé | A_FAIRE | — | — |
| M03-02 | Entraîner baselines et candidats | A_FAIRE | — | — |
| M03-03 | Évaluer le modèle retenu | A_FAIRE | — | — |
| M03-04 | Écrire interface de prédiction | A_FAIRE | — | — |

### M04 — Dashboard de suivi et prévision

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M04-01 | Construire la vue d'ensemble | A_FAIRE | — | — |
| M04-02 | Vue sécheresse | A_FAIRE | — | — |
| M04-03 | Vue barrages | A_FAIRE | — | — |
| M04-04 | Qualité, carte et export | A_FAIRE | — | — |

### M05 — Simulateur d'allocation

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M05-01 | Spécifier et valider les entrées | A_FAIRE | — | — |
| M05-02 | Implémenter référence et solveur | A_FAIRE | — | — |
| M05-03 | Créer écran de scénarios | A_FAIRE | — | — |
| M05-04 | Exporter et valider | A_FAIRE | — | — |

### M06 — Recette et livraison du MVP

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| M06-01 | Recette reproductible | A_FAIRE | — | — |
| M06-02 | Auditer qualité scientifique | A_FAIRE | — | — |
| M06-03 | Finaliser documentation et démo | A_FAIRE | — | — |
| M06-04 | Clore MVP et planifier V1 | A_FAIRE | — | — |

### V07 — Extension spatiale et acquisition multi-maille

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V07-01 | Choisir emprise et mailles | A_FAIRE | — | — |
| V07-02 | Acquérir séries climatiques | A_FAIRE | — | — |
| V07-03 | Élargir modèle et validation | A_FAIRE | — | — |
| V07-04 | Intégrer cartes multi-zones | A_FAIRE | — | — |

### V08 — Télédétection et besoins agricoles

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V08-01 | Acquérir les rasters | A_FAIRE | — | — |
| V08-02 | Calculer indices et surface d'eau | A_FAIRE | — | — |
| V08-03 | Estimer besoin agricole | A_FAIRE | — | — |
| V08-04 | Intégrer la vue télédétection | A_FAIRE | — | — |

### V09 — API, persistance et industrialisation

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V09-01 | Mettre en place PostgreSQL/PostGIS | A_FAIRE | — | — |
| V09-02 | Exposer FastAPI | A_FAIRE | — | — |
| V09-03 | Reconnecter interface et améliorer QA | A_FAIRE | — | — |
| V09-04 | Durcir et documenter | A_FAIRE | — | — |

### V10 — Assistant IA et RAG documentaire

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V10-01 | Préparer corpus documentaire | A_FAIRE | — | — |
| V10-02 | Définir outils contrôlés | A_FAIRE | — | — |
| V10-03 | Orchestrer LangGraph | A_FAIRE | — | — |
| V10-04 | Évaluer l'assistant | A_FAIRE | — | — |

### V11 — Recette complète V1

| ID | Tâche | État | Preuve (chemin / commande / résultat) | Date |
|---|---|---|---|---|
| V11-01 | Intégration de bout en bout | A_FAIRE | — | — |
| V11-02 | Audit final et documentation | A_FAIRE | — | — |
| V11-03 | Clore la version | A_FAIRE | — | — |

## Blocages, risques et conditions de décision

| ID | Sujet | Impact | État / action |
|---|---|---|---|
| R01 | Historique barrage < 4 saisons / multiannuel non confirmé | Pas de prévision fiable de réserves | Conserver suivi descriptif ; acquérir séries pluriannuelles, flux et capacité avant extension. |
| R02 | Une seule maille NASA dans pack | Pas de généralisation géographique démontrée | MVP point Marrakech ; V07 multi-mailles et validation spatiale. |
| R03 | Sentinel : métadonnées seulement | Télédétection indisponible au démarrage | Vérifier droits/quota et exporter petite zone en V08. |
| R04 | Demandes, prélèvements, règles et pertes réelles indisponibles | Optimisation opérationnelle non justifiée | Limiter M05 à scénarios explicitement fictifs. |
| R05 | SPI mensuel, petit échantillon train | Risque de surapprentissage / rareté sécheresse | Baselines, modèles simples, split temporel, rapport des effectifs. |
| R06 | Choix LLM et accès non définis | V10 potentiellement bloquée | Mode déterministe ; confirmer coût/accès éventuels avant appel payant. |
| R07 | Publication Git : écriture .git/config et réseau GitHub refusés dans l'environnement actuel | Commit/push non exécutables ici tant que les restrictions persistent | URL reçue : https://github.com/LaassriaAbdellah/AquaMind_AI.git ; plan préparé, aucun distant configuré ; attendre validation et accès. |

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
