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

## M02-01 — Présenter le SPI-3

**Pitch court :** « Je cumule trois mois de pluie, puis je compare ce cumul aux mêmes saisons du climat 1981–2010. J'ajuste une Gamma sur les cumuls positifs, traite les zéros séparément et convertis la position dans cette distribution en score normal. La calibration est figée ; les observations futures ne la modifient pas. »

**Pourquoi trois mois et douze ajustements ?** Le cumul décrit une anomalie pluviométrique sur une fenêtre plus longue qu'un mois. Une fenêtre finissant en août doit être comparée aux fenêtres juin–août de référence, pas à l'hiver. Aucun mois futur n'entre dans le cumul.

**Pourquoi Gamma, pas simplement moyenne/écart-type ?** Les cumuls positifs peuvent être asymétriques et non négatifs. La Gamma à deux paramètres représente forme et échelle ; la transformation normale s'applique à sa CDF, pas directement aux pluies brutes. Son adéquation est examinée avec réserves dans la section M02-02 ; une Gamma n'est pas correcte par définition pour toute série.

**Comment traiter zéro ?** q est la fraction des cumuls de référence égaux à zéro. H(x)=q+(1−q)G(x), puis SPI=Φ⁻¹(H). On utilise H(0)=q, sans randomisation. Plusieurs zéros ont alors le même score ; les zéros très fréquents demandent une interprétation prudente. Dans notre référence réelle, les cumuls de trois mois ne sont pas exactement nuls, même si des jours/mois peuvent être secs.

**Comment prévenir les infinis ?** On borne seulement la CDF entre 10⁻¹⁰ et 1−10⁻¹⁰ et on signale ce bornage. On ne prétend pas que la queue extrême est estimée précisément. Une référence entièrement nulle, constante ou insuffisante ne reçoit aucun faux score.

**Comment prouver l'absence de fuite ?** Les fonctions fit et transform sont séparées ; fit filtre 1981–2010 avant de calculer ses fenêtres. Un test change les valeurs post-2010 en valeurs extrêmes : paramètres, ID de calibration et SPI historiques sont inchangés. La calibration JSON se recharge sans différence. Les indices de 1981–2010 sont rétrospectifs ; les futurs backtests prédictifs commenceront après cette référence.

**Pourquoi 29 exemples pour janvier/février ?** Les fenêtres de début 1981 sont incomplètes, faute de novembre/décembre 1980. On les exclut sans inventer de pluie. Les autres mois ont 30 cumuls de référence. Des seuils logiciels (20 valides, 10 positifs) évitent certains ajustements inutilisables mais ne certifient pas la qualité climatologique.

**Que signifie le résultat de mars 1981 ?** 7,19 + 27,16 + 32,67 = 67,02 mm ; la transformation calibrée pour mars donne −0,707623. C'est un indice météorologique, ni un taux de remplissage ni une prévision. Le résultat calculé maximal +5,320 est examiné dans la section M02-02 ; sa rareté réelle n'est pas validée.

Formules, conventions, limites et références méthodologiques : `docs/spi3_method.md`.

## M02-02 — Défendre une validation avec réserves

**Comment avez-vous vérifié les douze Gamma ?** J'ai gardé la climatologie 1981–2010 figée et examiné les effectifs (29 ou 30 années), histogrammes/densités et diagrammes Q–Q. J'ai calculé une distance KS descriptive et un test Anderson–Darling par bootstrap paramétrique, adapté à des paramètres estimés. Les observations et scores restent inchangés ; seules les réplications statistiques sont simulées et étiquetées comme telles.

**Pourquoi réajuster dans le bootstrap ?** La forme et l'échelle sont inconnues et estimées sur l'échantillon. Chaque échantillon simulé doit subir la même estimation avant calcul de sa statistique ; seul loc=0 reste fixé. Sinon, on compare à une distribution nulle qui ne reproduit pas la procédure. J'utilise 499 réplications par mois avec graines fixées, puis Holm pour douze diagnostics. Cette procédure reste limitée par l'effectif et l'hypothèse d'indépendance interannuelle.

**Les ajustements sont-ils validés sans réserve ?** Non. Février et mars ont des p-values brutes de 0,038 et 0,012 ; aucune n'est sous 0,05 après Holm (minimum 0,144). Cela permet de conserver la Gamma comme représentation de travail avec réserves, sans prouver qu'elle décrit correctement les queues. Moyenne SPI proche de zéro et dispersion proche de un sur les données d'ajustement ne sont pas une validation externe.

**D'où vient −2,941 ?** Janvier 1995 : les pluies novembre–janvier font 9,65 + 1,65 + 0,05 = 11,35 mm, contre 118,114 mm en moyenne pour ces saisons de référence. C'est le minimum de cette référence de janvier. Le fichier brut reproduit les 92 jours ; la cause météorologique précise n'est pas vérifiée. La queue extrapolée reste incertaine, même pour une valeur présente dans l'échantillon.

**Comment expliquer +5,320 sans le supprimer ?** Août 2023 est le mois de fin d'une fenêtre juin–août de 123,08 mm. La référence estivale fait en moyenne 9,905 mm, avec un maximum de 32,80 mm. Un jour, le 27 juin, contient 101,74 mm dans les exports NASA et explique l'essentiel du total. Les dates et sommes concordent ; le calcul par la fonction de survie Gamma confirme le score à 1,14×10⁻¹⁰ près. On conserve la valeur, mais une pluie réelle intense ou un biais/une erreur du produit restent des hypothèses à vérifier sur une source indépendante.

**Est-ce un événement de période de retour immense ?** Je ne peux pas l'affirmer. La survie Gamma donne 5,19×10⁻⁸, mais avec 30 saisons la résolution empirique est de l'ordre de 1/31. Extrapoler aussi loin dépend fortement de la famille statistique ; cette valeur n'est ni une probabilité prédictive calibrée ni une fréquence réelle vérifiée. Deux exports du même produit ne sont pas deux références indépendantes.

**Pourquoi calculer une sensibilité en retirant une année ?** Pour voir combien chaque année de référence influence l'estimation, sans changer la production. Les plages obtenues sont [−3,608 ; −2,883] et [+5,222 ; +5,788]. Elles ne sont pas des intervalles de confiance et ne couvrent pas une erreur de source ou de famille de distribution. Aucun ajustement temporaire n'est sauvegardé dans la calibration.

**Avez-vous utilisé le futur pour améliorer le calcul ?** Non. Les diagnostics d'adéquation et les réajustements temporaires utilisent seulement 1981–2010. L'examen descriptif de 2023 ne sert pas à choisir une autre famille, à changer la référence ou à régler les modèles. La calibration et les scores sont conservés ; aucune classe ni table finale M02-03 n'est anticipée.

Support de présentation : `artifacts/reports/spi3/validation/index.html`. Méthode, résultats exacts et limites : `docs/m02_02_checks.md`.

## M02-03 — Classes, qualité et traçabilité

**Que contient la table finale ?** Une ligne par maille et mois, pluie mensuelle et cumul sur trois mois, SPI, classe climatique, indicateur de sécheresse nullable, qualité et raisons, effectif et référence de calibration. Le fichier adjacent conserve les versions, unités, règles, sources et checksums. Les 528 mois contiennent 526 SPI calculables ; les deux premières fenêtres restent incomplètes. Ce n'est pas encore le dataset supervisé SPI-3(t+1).

**Comment sont définies les classes ?** Sept classes suivant les seuils du tableau WMO : −2, −1,5, −1, +1, +1,5, +2. Les intervalles continus sont documentés sans arrondir les SPI avant classement. Le seuil mensuel `is_drought` est SPI ≤ −1, y compris exactement −1. Il y a 77 mois concernés ; cela ne représente pas 77 événements indépendants et ne segmente pas leur durée.

**Pourquoi un booléen nullable ?** Si le SPI est inconnu, affirmer « pas de sécheresse » serait faux. La classe et `is_drought` restent null ; le statut `missing` explique la fenêtre incomplète ou la calibration indisponible. La fonction de lecture CSV restaure cette distinction entre vrai, faux et inconnu, ainsi que les notes vides.

**Que signifie `suspect` ?** Une réserve explicite qui n'invalide pas automatiquement la valeur. Les 119 lignes concernées incluent les avertissements d'ajustement de février/mars et les observations à revoir. J'expose séparément les causes, sans confondre mauvaise distribution, pluie à confirmer et erreur arithmétique. Les 407 `ok` signifient uniquement que les contrôles implémentés passent, pas une validation indépendante.

**Quelles observations faut-il confirmer ?** Une règle conservatrice signale |SPI| ≥ 2, un cumul hors du minimum/maximum de sa saison de référence, ou une fenêtre contenant l'événement pluvieux déjà revu du 27 juin 2023. Leur union donne 35 mois, conservés avec score et classe. Le dernier critère porte sur juin–août 2023, car une seule pluie peut contribuer à trois fenêtres différentes. Aucun de ces indicateurs ne déclare que la donnée est erronée.

**Ces flags peuvent-ils devenir des features ML ou filtrer les résultats ?** Non. Certains dépendent du SPI observé ou d'un audit rétrospectif, donc les utiliser pour prévoir une cible ou exclure ses cas difficiles créerait une fuite ou biaiserait l'évaluation. La table les expose comme métadonnées de revue. Les règles de disponibilité et les splits chronologiques seront traités dans les tâches ML autorisées.

**Comment garantir la traçabilité sans republier les données ?** Le code et le contrat décrivent la recette ; le CSV local reçoit un identifiant déterministe lié au schéma et aux hashes d'entrée. Son sidecar donne le checksum exact, l'ID de calibration, les sources/licences connues ou inconnues et les réserves. Les hashes d'entrée sont revérifiés et tous les scores comparés à M02-01. Les données restent exclues de Git et aucun refit n'est effectué. La vérification M02-03 porte sur la table et ses labels ; le gel de phase attend M02-04.

Commandes et résultats réels : `docs/m02_03_checks.md`. Dataset : `data/processed/drought_monthly.csv` et son fichier `.metadata.json`.

## M02-04 — Expliquer le gel avant Machine Learning

**Pourquoi 119 suspectes mais seulement 35 confirmations demandées ?** Les deux critères ont des rôles différents. Parmi les SPI calculables, 87 sont associés aux mois février/mars dont l'ajustement Gamma donne une alerte brute ; 35 nécessitent une confirmation liée à l'observation ou à sa queue. Trois lignes appartiennent aux deux groupes : mars 1996, mars 2000, février 2019. L'union fait donc 87 + 35 − 3 = 119. En groupes exclusifs : 84 calibration seule, 32 confirmation seule, 3 les deux. Février 1981 porte aussi une alerte de calibration mais reste missing car son SPI est indéfini. Aucune de ces lignes n'est supprimée.

**Comment justifier chaque observation ?** Le CSV de revue liste les 119 dates, scores, classes, motifs et groupe exclusif. Les 35 confirmations combinent des critères qui se recouvrent : 32 |SPI|≥2, 16 cumuls hors de la plage saisonnière de référence, trois fenêtres contenant le jour pluvieux revu. Une alerte de distribution ne déclare pas qu'une pluie est fausse ; une confirmation demandée ne constitue pas non plus une erreur démontrée. Les critères ne servent pas à filtrer les cas difficiles en ML.

**Quelle preuve de reproductibilité avez-vous ?** Je reconstruis la table en mémoire avec la calibration et les diagnostics sauvegardés, puis je compare son contenu et le checksum de ses octets CSV à l'export existant. Le hash est identique. Je ne réécris ni la calibration ni les données. Un manifeste conserve les versions, les empreintes du code/configuration/artefacts et la preuve pytest. Il détecte les changements mais ne remplace pas une validation scientifique indépendante.

**Comment avez-vous vérifié la fuite temporelle ?** Dans un scénario de test fictif en mémoire, je remplace les pluies après 2010 par 1e9 mm : l'ajustement obtenu est exactement la calibration figée. Je remplace ensuite les observations après décembre 2021 : les SPI jusqu'à cette date sont identiques à ceux calculés sur le préfixe historique. Les cumuls réels sont aussi comparés à une somme arrière de trois mois. Les indices de référence restent rétrospectifs ; cela ne valide pas encore les features ni leur disponibilité, qui relèvent de M03.

**Pourquoi seulement quatre cas pytest lors de la clôture ?** Les tests existants des étapes précédentes sont documentés. Je sélectionne les risques essentiels pour le gel : somme glissante avec trou/couverture, deux cas analytiques Gamma et masse zéro, propagation des manquants jusque dans les classes/qualité. Les quatre passent en 2,28 s, avec sortie archivée. Les contrôles d'intégration sur les données réelles complètent ces tests sans réexécuter l'EDA, les douze bootstraps ou toute la suite du projet.

**Que signifie figer les livrables ?** Le manifeste M02-SPI3-v1 fixe les entrées attendues de la phase suivante et refuse des fichiers différents. Les sources normalisent les fins de ligne Windows, les données utilisent leurs octets exacts, et seul le timestamp de génération du sidecar est exclu de son empreinte logique. Les fichiers locaux référencés doivent être préservés ensemble. Une nouvelle génération de rapports horodatés peut créer un nouvel identifiant même à scores égaux : toute évolution nécessite revue explicite, pas un remplacement silencieux.

**Le Machine Learning est-il déjà réalisé ?** Non. M02 livre un indice et une table traçables, pas un modèle ni des performances. La cible prévue est SPI-3(t+1), avec splits par date cible. Les données et leurs retards doivent être disponibles à l'émission, les transformations seront ajustées selon les splits, et les baselines seront comparées sur les mêmes dates. Le gel technique avec réserves n'est ni la validation utilisateur de clôture, ni une publication GitHub réussie.

Support reproductible : `scripts/verify_spi_release.py`, `docs/m02_freeze_manifest.json` et `docs/m02_04_checks.md`. Publication manuelle : `docs/m02_release_plan.md`.
