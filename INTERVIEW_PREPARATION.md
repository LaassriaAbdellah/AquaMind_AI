# AquaMind AI — préparation aux entretiens

## M00-01 — Traçabilité et versionnement

**Pourquoi SHA-256 ?** Une empreinte décrit le contenu d'un fichier et permet de détecter une modification lors d'une copie ou d'une reprise. Elle ne prouve ni la provenance officielle ni la qualité scientifique. Ici, les premières empreintes des neuf entrées sont dans `docs/input_inventory.json` ; aucune empreinte préalable du ZIP n'est disponible.

**Pourquoi conserver les sources intactes ?** Pour pouvoir reproduire les transformations et distinguer anomalie source et erreur de traitement. Les sorties futures seront séparées dans `data/`.

**Que vérifie-t-on sur un XLSX ?** C'est un conteneur ZIP de fichiers XML : CRC et lecture XML détectent des corruptions structurelles. Ils ne valident pas les cellules ni les unités ; cette lecture métier est prévue en M01.

**Git et GitHub ?** Git conserve l'historique local ; GitHub héberge un distant facultatif. Le dépôt local est initialisé, sans commit ni distant à ce stade. `.gitignore` évite l'ajout accidentel de données et de secrets ; il ne retire pas un secret déjà suivi.

**Pourquoi pas de pandas pour cet inventaire ?** La bibliothèque standard suffit au comptage CSV, au hash et aux contrôles XLSX structurels. L'environnement analytique isolé est prévu en M00-02.

## M00-02 — Environnement reproductible

**Pourquoi un venv ?** Il isole les bibliothèques du projet de Python global. Utiliser son interpréteur explicitement évite les problèmes d'activation PowerShell. Un conteneur serait une alternative plus coûteuse à maintenir au démarrage.

**Requirements et lock ?** Le premier fichier décrit les dépendances directes ; le lock fixe aussi les versions transitives réellement installées. Cela réduit les changements involontaires ; ce n'est pas une garantie universelle entre systèmes et versions de Python.

**Pourquoi un package src et une installation éditable ?** `import aquamind` utilise le package installé ; les modifications du code sont immédiatement disponibles sans bricoler PYTHONPATH. Le packaging prépare la réutilisation du calcul dans les futurs scripts et l'interface.

**Rôle des dépendances ?** pandas/NumPy : tables et calcul ; openpyxl : sources XLSX ; SciPy : distributions SPI et solveur linéaire ; scikit-learn : modèles simples et évaluation ; Plotly : graphiques interactifs ; Streamlit : interface locale ; pytest : vérifications hors réseau. Les dépendances transitives sont imposées par ces outils. Pas de framework profond, service cloud ou infrastructure V1 ajouté.

**Que prouve le smoke test ?** Que le package et les modules du MVP se chargent dans l'environnement installé. Il ne valide ni la méthode SPI ni un modèle ; ces preuves viendront aux étapes correspondantes. Un test ciblé et `pip check` limitent le temps de vérification de cette étape.

## M00-03 — Contrats et séparation des responsabilités

**Qu'est-ce qu'un contrat de données ?** Une définition des colonnes, types, unités, clés et règles d'absence. Le premier validateur météo refuse une date invalide, un doublon ou un nombre stocké comme texte ; il ne nettoie pas les données à la place du pipeline. Les six schémas prévus sont décrits dans `docs/data_contracts.md`.

**Pourquoi TOML ?** Python 3.11 le lit avec `tomllib`, sans dépendance supplémentaire. Une configuration partagée évite des chemins et périodes différents dans chaque module. `project_path` utilise la racine du dépôt et rejette les sorties hors dépôt ou dans `inputs/` ; rien n'est créé à la lecture.

**Pourquoi séparer data, features, models et scenarios ?** Pour réutiliser les calculs dans les scripts et Streamlit, tester chaque responsabilité et éviter une logique métier enfermée dans l'interface. Seul le contrat météo est implémenté à ce stade ; les autres modules sont réservés.

**Pourquoi séparer référence et splits ?** La référence 1981–2010 définit le climat utilisé pour SPI. Les cibles train/validation/test suivent ensuite chronologiquement. Vérifier la configuration empêche un chevauchement déclaré, mais ne prouve pas l'absence de fuite dans un futur pipeline : les dates de disponibilité et les transformations devront aussi être contrôlées en M02/M03.

## M00-04 — Jalon et preuves d'exécution

**Pourquoi des logs JSON ?** Un fichier par exécution conserve les vérifications, leur statut et l'heure UTC, sans écraser le précédent. `scripts/verify_project.py` renvoie aussi un code de sortie non nul en cas d'échec ; un futur script peut ainsi s'arrêter proprement. Les logs restent locaux ; la synthèse utile est conservée dans les preuves de phase.

**Pourquoi ne pas relancer tous les tests à chaque clôture ?** Les modules testés en M00-03 sont inchangés. On réutilise la preuve des 11 tests et on vérifie les nouveaux besoins du jalon : démarrage du contrôle, logs, état des dépendances et intégrité des entrées. `--tests` permet une nouvelle exécution quand un changement de code le justifie.

**Quel piège dans .gitignore ?** `data/` s'applique aux dossiers de ce nom à tous les niveaux, dont `src/aquamind/data/`. `/data/` ne vise que le dossier racine des données. Avant le premier commit, examiner les fichiers non ignorés évite de publier un package incomplet.
