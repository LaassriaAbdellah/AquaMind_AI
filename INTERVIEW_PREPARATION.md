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

## M01-01 — Préparer les bruts sans les transformer

**Pourquoi réutiliser l'inventaire ?** Si la taille et le SHA-256 de tous les octets sont identiques, les effectifs déjà comptés en M00 s'appliquent aux copies. Recompter chaque CSV ne renforce pas utilement cette étape ; les contrôles métier et agrégations restent à faire.

**Pourquoi refuser un écrasement ?** Une copie divergente peut être un travail existant ou une corruption. Le pipeline s'arrête, sans remplacer silencieusement ce fichier ni changer la source. Relancer sur des fichiers identiques les réutilise sans réécriture.

**Manifest et registre : quelle différence ?** Le manifest trace fichiers physiques, chemins, tailles, empreintes et lectures. Le registre ajoute origine, licence et périodes. Une licence ou une date de téléchargement inconnue reste explicitement inconnue ; la date d'inspection locale n'est pas une date de collecte officielle.

**Que prouve la lecture XLSX ?** Que les copies s'ouvrent avec le lecteur effectivement installé et que des cellules sont accessibles. Une prévisualisation ne valide pas encore les dates et les valeurs de chaque barrage ; la comparaison détaillée appartient à M01-03.

## M01-02 — Nettoyage météo et chevauchement

**Pourquoi ne pas concaténer les CSV NASA ?** Ils décrivent la même maille et partagent 9 132 dates. Une concaténation doublerait les jours 2000–2024 et fausserait les agrégations. On conserve le cœur pluie/température du long historique et on rattache les variables supplémentaires par date après comparaison.

**Pourquoi laisser des nulls avant 2000 ?** Les cinq variables supplémentaires n'ont pas été fournies pour cette période. Une interpolation inventerait une disponibilité et pourrait fausser les modèles. Leur statut `not_provided` distingue cette limite d'un trou au sein d'une période couverte.

**Nettoyage signifie-t-il supprimer les extrêmes ?** Non. Une pluie négative est signalée et conservée pour audit ; un -999 de manque devient null. Un extrême positif ne peut être déclaré faux sans preuve. Les seuils de température utilisés sont des garde-fous larges, pas un ajustement statistique sur tout l'historique.

**Pourquoi ne pas compléter les manquants avec le second fichier ?** Une valeur manquante du long fichier reste manquante même si l'autre fournit un chiffre : le désaccord de disponibilité reste traçable. Aucun mélange silencieux ni ajustement fondé sur des dates futures. Les transformations ML apprises seront ajustées sur train à l'étape appropriée.

**Quelle taille d'échantillon annoncer ?** 16 071 lignes quotidiennes nettoyées, mais pas 16 071 exemples pour une prévision mensuelle. Agrégation, SPI, retards et splits détermineront ensuite les effectifs ML réels.

## M01-03 — Cohérence des observations de barrages

**Pourquoi un dam_id distinct du nom ?** Un identifiant stable évite de dépendre des abréviations d'affichage. `configs/dams.toml` définit le lien explicite avec le libellé source, conservé dans chaque ligne. Cela ne fournit pas de coordonnées vérifiées.

**Pourquoi des points de pourcentage ?** Un taux publié de 50,01 % face à un recalcul de 50 % diffère de 0,01 point ; ce n'est pas une erreur relative de 0,01 %. On garde le taux publié et on stocke le recalcul séparément pour l'audit.

**Pourquoi ne pas ajouter le 8 novembre ?** Il n'existe pas d'observation exploitable dans les données fournies. Une interpolation de réserve créerait une estimation qu'on ne doit pas présenter comme mesure. Le rapport rend le manque visible pour chaque barrage.

**Que garantit la provenance ?** Le CSV adapté et les XLSX originaux sont reliés par noms, hashes et périodes déclarées. Cela garantit leur identité documentaire, sans prétendre avoir rapproché chaque cellule. Les quatre mois restent destinés au suivi descriptif, pas à une prévision hydrologique fiable.

## M01-04 — EDA, couverture et préparation au SPI

**Pourquoi un module et un notebook ?** `aquamind.data.eda` calcule les tables et figures ; le notebook raconte la démarche pour l'entretien, appelle ces fonctions et affiche leurs sorties réelles. Le code est réutilisable sans Jupyter dans le futur pipeline. Le notebook source est versionné sans données embarquées ; sa copie exécutée et le rapport HTML sont locaux.

**Pourquoi une pluie mensuelle incomplète est-elle nulle ?** Additionner 30 jours sur 31 comme s'il s'agissait du mois entier sous-estimerait la pluie, donc pourrait créer artificiellement un déficit dans le SPI. Les jours attendus incluent les années bissextiles et les frontières des mois. Une température manquante n'annule pas une pluie complète : indicateurs de couverture distincts.

**Pourquoi le graphique saisonnier utilise-t-il 1981–2010 ?** C'est la période de référence prévue pour SPI, avec 30 mois par mois calendaire dans ces données. Une analyse descriptive 1981–2024 est possible, mais ne doit pas devenir une transformation apprise avec le futur ni servir à régler un modèle sur le test.

**Que signifie +0,307 °C/décennie ?** La pente d'une droite descriptive des températures annuelles de cette maille sur 1981–2024. Sans analyse dédiée de significativité, d'autocorrélation ou d'attribution, ce n'est ni une preuve causale ni une prévision. La pluie est très variable et la pente descriptive positive ne doit pas être remplacée par un récit de baisse non observé.

**Pourquoi les réserves ne sont-elles pas corrélées à la météo ?** Leurs dates sont 2026 contre une météo arrêtée en 2024. Une corrélation ou une attribution à la sécheresse sur ce pack serait invalide. On décrit séparément les variations et le jour absent.

**Pourquoi ces outils Jupyter ?** nbformat fournit le format standard, nbclient exécute réellement les cellules, ipykernel utilise le Python du venv. Ce sont des outils de présentation facultatifs (installation/lock séparés), pas des dépendances du calcul ou de Streamlit. Un serveur Jupyter complet n'est pas requis ; VS Code peut servir d'interface.
