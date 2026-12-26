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

Support reproductible : `scripts/verify_spi_release.py`, `docs/m02_freeze_manifest.json` et `docs/m02_04_checks.md`. Publication manuelle : `docs/history/m02_release_plan.md`.

## M03-01 — Construire un dataset supervisé sans fuite temporelle

**Quel est l'objectif de cette étape ?** Transformer l'historique mensuel en paires X(t), y(t+1), avec y = SPI-3 du mois prochain. La table contient les données nécessaires aux modèles et aux baselines, sans encore les entraîner. Il y a 96 exemples train, 36 validation et 36 test, et non 16 071 exemples quotidiens ni 528 exemples train.

**Quelles variables avez-vous retenues ?** Dix variables prévues avant entraînement : SPI et pluie au mois t et aux deux mois précédents, cumul trois mois au mois t, anomalie de pluie par rapport au même mois moyen 1981–2010, sinus/cosinus du mois cible. Le calendrier futur est connu ; la pluie du futur ne l'est pas. Le choix reste simple pour un petit échantillon et devra être évalué honnêtement face aux baselines. Certains cumuls et retards sont corrélés par construction.

**Pourquoi sinus/cosinus ?** Ils encodent un cycle : décembre et janvier restent proches dans cette représentation. L'angle est 2π×(mois cible−1)/12. Ces valeurs déterministes ne nécessitent aucun ajustement sur les observations de test.

**Comment empêcher un shift de sauter un mois absent ?** Je reconstruis le calendrier mensuel avant les décalages. Une date absente devient une ligne inconnue, pas « le mois précédent disponible ». X ou y manquants rendent la paire non éligible avec un motif ; rien n'est interpolé. Dans les périodes train/validation/test réelles, les 168 paires sont complètes.

**Les anomalies ne créent-elles pas de fuite ?** Leur moyenne saisonnière est estimée exclusivement sur la référence 1981–2010, entièrement antérieure aux cibles ML. Les scalers, imputations et réglages de modèles ne sont pas ajustés ici ; ils relèvent de M03-02 sur les périodes autorisées. Modifier les données futures dans un test ne modifie ni cette climatologie ni les features antérieures.

**Pourquoi la première cible train utilise-t-elle décembre 2010 ?** Le split se fait sur la date cible. Pour janvier 2011, X est observé au plus tard en décembre 2010 ; c'est un contexte passé autorisé, pas un exemple d'entraînement dont la cible serait dans la référence. De même, le début de validation peut utiliser les observations passées de fin 2018, sans que ses cibles entrent dans le train.

**Le chevauchement des fenêtres SPI est-il une fuite ?** SPI-3(t+1) contient les pluies de t−1, t et t+1 ; les deux premières sont déjà connues à la coupure théorique. Leur présence dans X est légitime. La pluie de t+1 reste exclue des entrées. Ce chevauchement et l'autocorrélation rendent les exemples dépendants et justifient une baseline de persistance forte ; seul un comparatif chronologique ultérieur dira si le ML apporte quelque chose.

**Comment gérez-vous les dates réelles de disponibilité ?** Elles ne sont pas fournies. Avec accord explicite de l'utilisateur, j'utilise un backtest rétrospectif dont `nominal_issue_date` est une coupure théorique en fin de mois. `actual_issue_date` reste inconnue. Les tests vérifient la chronologie des observations, pas la publication effective NASA ; je ne prétends donc pas avoir validé une prévision opérationnelle. Le contrat des véritables prévisions reste distinct.

**Pourquoi ne pas supprimer les lignes suspectes ?** Les réserves M02 servent à informer et à prioriser une confirmation. Certaines dépendent du SPI observé ou d'un audit ultérieur : les utiliser comme features ou exclure automatiquement les cibles difficiles biaiserait la comparaison. Aucun des 168 exemples n'est éliminé pour qualité ; le +5,320 d'août 2023 reste une cible de test, sans réglage sur ce résultat.

**Que signifie figer le test à cette étape ?** Le contenu, les dates et les dix features sont associés à des hashes avant entraînement. Le module refuse d'écraser un export différent. Ce n'est pas une restriction d'accès : les labels sont présents sur disque, mais aucune métrique ni décision de modèle ne doit être calculée sur eux pendant la sélection. Le train servira à l'ajustement, la validation au choix, puis le test à l'évaluation finale autorisée.

**Quelles vérifications avez-vous réellement faites ?** Cinq tests ciblés : alignement et frontières de splits, invariance aux modifications futures/flags, trous et manquants, dates/doublons invalides, protection des exports scellés. Résultat : 5 passed in 3.91s. L'export réel a également été relu, les ensembles cibles vérifiés disjoints, et une seconde génération a reproduit les mêmes fichiers et manifestes. Aucun modèle ni score de performance n'est encore livré.

Commandes et preuves : `docs/m03_01_checks.md`. Features réutilisables : `src/aquamind/features/supervised.py`. Spécification du dataset et du test : `docs/m03_01_dataset_manifest.json`.

## M03-02 — Défendre un comparatif simple et sans test utilisé

**Quelles références faut-il battre ?** D'abord la persistance : je prédis SPI-3(t+1)=SPI-3(t), sans ajustement. Elle exploite naturellement le chevauchement de deux mois entre les fenêtres SPI voisines. J'ajoute la moyenne des SPI cibles du train pour chaque mois calendaire, soit huit exemples par moyenne. Cette climatologie ML 2011–2018 est distincte de la référence Gamma 1981–2010 qui définit le SPI.

**Pourquoi Ridge avec seulement 96 observations ?** Une relation linéaire régularisée limite les paramètres et réduit les coefficients excessifs face aux variables corrélées. L'objectif minimise somme des erreurs au carré + alpha×somme des coefficients au carré. Un alpha plus élevé impose une pénalité plus forte, avec un compromis biais/variance ; cela ne garantit pas l'absence de surapprentissage. Je n'ajoute pas de forêt, boosting, polynômes ni sélection automatique sans justification sur ce petit échantillon.

**Pourquoi standardiser des features alors que SPI est déjà normalisé ?** Les prédicteurs mélangent SPI, pluie en mm, cumuls et sinus/cosinus. Sans mise à l'échelle, une pénalité sur les coefficients dépendrait arbitrairement des unités. StandardScaler apprend moyennes et écarts-types sur les 96 lignes train ; validation reçoit uniquement transform/predict. La cible reste en unités SPI, non standardisée à nouveau. Les coefficients de variables corrélées ne sont pas des effets causaux ni une importance fiable isolément.

**Comment choisir alpha sans multiplier les essais ?** Le protocole a fixé 1, 10 et 100 avant le premier comparatif. Aucun réglage supplémentaire n'a été essayé après les résultats. La MAE de validation est le critère principal, RMSE complémentaire et départage documenté en cas d'égalité ; une baseline meilleure serait retenue. Le solveur SVD est déterministe, donc aucun seed de modèle aléatoire n'est nécessaire.

**Pourquoi MAE et RMSE ?** MAE est l'erreur absolue moyenne en unités SPI et exprime une erreur typique ; RMSE pénalise davantage les grosses erreurs. Elles ne sont pas des taux de sécheresse correctement prévus. MAPE convient mal à une cible nulle ou négative. Les métriques de sécheresse au seuil −1 seront traitées dans la tâche d'évaluation autorisée, sans annoncer de probabilités calibrées ici.

**Quels résultats avez-vous obtenus ?** Sur les mêmes 36 mois 2019–2021 : persistance MAE 0,979824/RMSE 1,238291 ; climatologie 1,021298/1,320394 ; Ridge alpha=1 0,724211/0,947972. La réduction de MAE de validation est de 26,1 % face à la persistance, meilleure baseline. Alpha=10 donne MAE 0,724357, à seulement 0,000146 : je ne prétends pas que alpha=1 soit un optimum fiable. Il gagne selon le critère exact fixé, mais sa différence avec 10 est négligeable en pratique.

**Ces résultats prouvent-ils une bonne généralisation ?** Pas encore. La MAE train du Ridge choisi est de 0,563701 contre 0,724211 en validation. L'écart peut refléter l'optimisme du fit et des différences de périodes. La validation sert au choix de trois forces de pénalité, donc le score gagnant est optimiste ; 36 mois dépendants ne démontrent pas une supériorité significative. Le test 2022–2024, encore non évalué, reste nécessaire. Les réserves scientifiques M02 et la disponibilité opérationnelle inconnue s'appliquent toujours.

**Avez-vous touché au test ?** Son fichier est seulement lu comme octets pour comparer son hash, sans parser ses colonnes ni labels, et aucune prédiction ou métrique n'est calculée. Le chemin de chargement refuse explicitement test et table globale. Un test complet utilise un fichier sentinelle qui n'est même pas un CSV valide : l'exécution réussit parce que seules les tables train/validation sont chargées. Un scellé fixe la décision avant la prochaine étape ; il ne constitue pas un contrôle d'accès physique aux labels.

**Que se passera-t-il ensuite ?** Après validation explicite de M03-02, M03-03 pourra reproduire le fit train seul alpha=1 et évaluer une fois selon le protocole documenté, avec les baselines sur les mêmes dates. Aucun refit train+validation, nouvelle recherche ou modification après lecture du test n'est préparé silencieusement. La sérialisation de l'estimateur et l'interface d'inférence relèvent de M03-04 ; aujourd'hui seuls les diagnostics, prédictions de validation et décision reproductible sont livrés.

**Quelles vérifications sont effectives ?** Cinq tests ciblés passent en 8,66 s : baselines, métriques analytiques, apprentissage du scaler/train seul, sélection honnête des baselines/départage et interdiction de parser le test. La réexécution réelle donne les mêmes métriques et décision, 36 dates identiques par candidat, scalers ajustés sur 96 lignes et hash test inchangé. Aucun ancien test, bootstrap ou pipeline de données relancé.

Protocole et preuve : `configs/training.json`, `docs/m03_02_checks.md`, `docs/m03_02_selection.json`. Présentation hors réseau : `artifacts/reports/model_selection/validation_predictions.html`.

## M03-03 — Présenter le test sans masquer ses limites

**Qu'avez-vous évalué ?** Exactement Ridge alpha=1 sélectionné auparavant, avec son scaler ajusté uniquement sur les 96 mois train. Pas de fusion train+validation ni de nouvelle optimisation. Persistance et climatologie train sont comparées sur les mêmes 36 cibles 2022–2024. Les 36 lignes restent dans les scores, y compris les valeurs extrêmes et suspectes.

**Quels résultats principaux ?** MAE/RMSE : Ridge 0,644916/0,850455 ; persistance 0,964570/1,345156 ; climatologie 1,075953/1,460914. La MAE baisse de 33,1 % face à la persistance sur ce test. Ce résultat concerne une maille et trois années rétrospectives, pas une promesse pour d'autres bassins ou périodes.

**Une bonne MAE fait-elle une bonne alerte sécheresse ?** Non. Ridge ne détecte que 2 des 8 mois secs au seuil −1 : rappel 25 %, six faux négatifs, zéro faux positif, F1 0,40. La persistance détecte aussi 2/8, mais avec six fausses alertes. Les deux détections Ridge sont janvier/février 2024 ; plusieurs débuts ou situations modérées sont manqués. Une amélioration continue du SPI ne garantit donc pas une bonne sensibilité au seuil.

**Pourquoi ne pas annoncer fièrement 100 % de précision ?** C'est 2 bonnes alertes sur seulement 2 alertes, pas une probabilité calibrée ni une estimation stable. Chaque mois sec représente 12,5 points de rappel. La climatologie ne prédit aucun mois sec : sa précision est indéfinie ; son rappel et F1 sont nuls. Je conserve les indéfinis au lieu d'inventer une valeur rassurante.

**Que signifie le biais ?** J'utilise prévision moins observation. Positif signifie une prévision plus humide. Le biais Ridge global +0,114 paraît petit, mais monte à +0,771 sur les huit mois secs, ce qui atténue trop la sévérité de la sécheresse. Des erreurs positives dans le sec et négatives dans l'humide peuvent se compenser ; une moyenne proche de zéro n'est pas suffisante. La persistance a un biais global presque nul tout en ayant des erreurs plus élevées.

**Comment se comporte le modèle sur les extrêmes ?** Août 2023 +5,320 observé devient +2,871 prévu, et janvier 2024 −2,684 devient −1,398. La persistance est meilleure sur ces deux cas, même si Ridge gagne globalement. Le seul cas sec extrême et les deux cas humides extrêmes ne permettent pas de valider une aptitude générale aux extrêmes. L'indice d'août lui-même dépend d'une queue Gamma et d'une pluie source non confirmées indépendamment.

**Le gain global est-il réparti uniformément ?** Non. En septembre 2023, l'observation revient à +0,069, mais la persistance reste à +5,320 ; Ridge prévoit +1,358. Ce mois représente 42,3 % de l'erreur quadratique totale de persistance et 34,4 % de la réduction totale d'erreur absolue entre les deux méthodes. Je montre cette concentration plutôt que de supprimer le cas ou d'attribuer tout le gain à une capacité générale de prévision.

**Comment avez-vous analysé les observations suspectes ?** Je joins leurs flags après prédiction, sans entraîner ni filtrer selon ces informations. Dans le test, 11 cibles suspectes portent 60,4 % de l'erreur quadratique Ridge ; cinq demandant confirmation portent 54,9 %, groupes qui se recouvrent. Les 19 contextes contenant au moins un SPI d'entrée suspect sont aussi distingués. Une cible marquée ok peut avoir des entrées incertaines, comme septembre 2023. Ce sont des contributions descriptives, pas une preuve que la qualité a causé l'erreur ni une estimation du résultat après correction.

**Pourquoi aucun intervalle ou probabilité de sécheresse ?** Aucun protocole d'intervalle n'a été validé sur les 36 mois de validation dépendants, avec contrôle de couverture. Ajuster maintenant des intervalles sur les résidus du test et leur attribuer une garantie serait injustifié. Je fournis effectifs, erreurs, biais et sous-groupes comme diagnostics d'incertitude, sans fausse couverture nominale. Les dates réelles de disponibilité restent inconnues ; la coupure fin de mois est théorique et rétrospective.

**Comment garantir une seule évaluation ?** La première exécution autorisée enregistre les 108 prédictions et un reçu avec hashes/compteur égal à un avant les graphiques. Les exécutions suivantes lisent ce cache, sans nouveau fit ni parsing du test. Un contrôle réel a désactivé le fitter et interdit toute lecture CSV hors cache : le rapport a été reproduit. Cela protège la traçabilité, sans prétendre empêcher physiquement un accès manuel aux labels.

**Quelles vérifications avez-vous réellement exécutées ?** Cinq tests passent en 4,50 s : biais/confusion connus, indéfinis et groupes vides, cache utilisé une fois et changements refusés, prédictions insensibles aux labels du test, flags ajoutés après prévision et partitions d'erreurs cohérentes. Les seuils et paramètres sont restés fixes ; aucun ancien test, bootstrap ou ETL n'a été rejoué.

**Quelle conclusion et quelle suite ?** Garder Ridge pour estimer le SPI continu rétrospectif, tout en indiquant qu'il manque 75 % des mois secs dans ce test. Ne pas le présenter comme une alerte autonome fiable. Toute amélioration ultérieure devra avoir un protocole/version et une évaluation indépendante, pas retoucher ce test jusqu'à obtenir un résultat meilleur. M03-04 attend l'autorisation explicite et ne doit pas faire passer ces limites sous silence dans l'inférence ou la démo.

Rapport et visualisations : `docs/m03_03_checks.md`, `artifacts/reports/final_evaluation/index.html`. Protocole/reçu : `configs/evaluation.json`, `docs/m03_03_test_result.json`.

## M03-04 — Inférence figée et bilan de la phase

**Pourquoi un JSON plutôt qu'un nouvel entraînement ou un pickle ?** Le modèle retenu est linéaire. Les moyennes, échelles, coefficients et intercept déjà archivés suffisent à reproduire exactement sa fonction : `b + somme(beta_j * (x_j - moyenne_train_j) / echelle_train_j)`. Copier ces paramètres ne réestime rien ; alpha=1 et les 96 cibles train restent inchangés. JSON est inspectable, versionnable et ne désérialise pas d'objets exécutables. Aucun nouveau package. Il faut néanmoins conserver la recette exacte des features et leur ordre.

**Comment démontrez-vous l'équivalence ?** Le JSON relu reproduit les 36 prédictions de validation archivées, avec un écart maximal réel de 0.0. Le test n'est pas rouvert pour ajuster ou comparer des paramètres : ses 36 prédictions Ridge sont simplement copiées du cache vérifié dans forecast.csv. Le script de livraison interdit les appels à Ridge.fit/StandardScaler.fit et la lecture des CSV supervisés train/test/global. Compteur d'évaluation test toujours égal à un ; calibration, test et reçu intacts.

**Que vérifie l'interface ?** Liste de dix features explicites, valeurs numériques finies, grille connue, dates ISO, mois cible suivant, coupure nominale de fin de mois, clés uniques et émission réelle inconnue. L'ordre des colonnes dans le fichier n'affecte pas l'ordre des coefficients. Les outcomes et flags supplémentaires sont ignorés comme entrées. Un manquant provoque ValueError : l'écran doit indiquer indisponible, sans inventer une valeur. Ces contrôles ne prouvent ni la qualité météorologique de la source ni sa disponibilité historique réelle.

**Quelles dates afficher dans une démonstration ?** Dernière observation source : 31 décembre 2024. Dernière cible archivée : décembre 2024, avec features de novembre. Le champ issue_date réel reste vide ; nominal_issue_date est seulement théorique. kind=retrospective_prediction et operational_validation=false empêchent de présenter le résultat comme une prévision actuelle. L'export n'ajoute aucune observation de janvier 2025 ni faux flux live.

**Quel bilan présenter honnêtement ?** Ridge améliore la MAE test de 33,1 % par rapport à la persistance (0,644916 contre 0,964570) sur les mêmes 36 mois. Mais rappel sécheresse 2/8, six faux négatifs, biais sec +0,771 et extrêmes atténués. Une date représente 34,4 % du gain total d'erreur absolue. Une maille, 96 exemples train, trois années test et fenêtres dépendantes limitent la généralisation. Les queues Gamma, les 119 signalements historiques dont 35 confirmations et leurs sous-groupes test restent documentés ; aucun retrait ni causalité arbitraire. Aucune probabilité ou couverture d'intervalle validée.

**Quels tests et quelles limites de reproductibilité ?** Cinq tests ciblés réels réussis en 3,18 s pour M03-04 ; les 15 tests précédents de M03 ne sont pas répétés. La vérification réelle de livraison passe sans fit. Un clone contient le petit JSON de paramètres mais pas les observations, caches et artefacts locaux exclus de Git : ceux-ci sont nécessaires pour régénérer les exports historiques. L'environnement neuf n'a pas été réinstallé pendant cette clôture. Toute évolution du modèle exige un nouveau protocole et une évaluation indépendante, pas un réglage répété sur ce test exposé.

**Quelle suite ?** M03 technique GO, 4/4 tâches, sous réserves scientifiques ; attendre la validation du jalon et la publication manuelle. M04 reste non commencée. La nouvelle règle AGENTS autorise l'exécution autonome des tâches à l'intérieur d'un jalon expressément autorisé ; documentation et tests restent obligatoires, validation et commit/push manuels en fin de jalon.

Références projet : `docs/m03_04_checks.md`, `docs/model_card.md`, `docs/m03_04_release.json`, `configs/frozen_model.json`, `scripts/verify_model_release.py`.

## M04 — Présenter le dashboard

**Pourquoi Streamlit ?** Il permet de brancher une interface directement sur les fonctions Python testées, sans API ni base de données. Dash ou un front React donneraient plus de contrôle, mais demanderaient plus de temps. Limite : Streamlit réexécute le script à chaque interaction, d'où la mise en cache du chargement.

**Comment garantir que l'écran affiche les bons chiffres ?** Chaque fichier est comparé à l'empreinte SHA-256 enregistrée lors de sa validation. S'il est absent ou modifié, l'application affiche une erreur et aucune valeur. Les tests comparent aussi les indicateurs et les courbes aux CSV.

**Pourquoi la carte ne montre-t-elle qu'un point ?** Nous n'avons qu'un point de grille NASA. Colorer tout le bassin inventerait une information spatiale. Les barrages n'y figurent pas, car leurs coordonnées ne sont pas vérifiées. Le repère n'a pas de fond de carte, car ceux de Plotly se téléchargent sur Internet.

**Pourquoi la courbe des barrages est-elle coupée ?** Le 8 novembre 2026 manque dans la source. Relier les points suggérerait une mesure qui n'existe pas.

**Pourquoi ne pas croiser pluie et barrages ?** La météo s'arrête fin 2024 et les barrages commencent en août 2026. Aucune date n'est commune.

**Où est l'intervalle de confiance ?** Il est affiché « non estimable ». Aucun intervalle n'a été validé en M03, et en afficher un donnerait une fausse garantie.

**Quel message retenir de l'écran Sécheresse ?** Le modèle réduit l'erreur moyenne de 33 % face à la persistance, mais manque six mois secs sur huit. Il estime l'indice ; il ne constitue pas une alerte.

**Comment l'avez-vous testé ?** Sept tests automatiques, puis un rendu dans Chrome avec le réseau externe bloqué. Cette relecture visuelle a révélé des défauts que les tests ne voyaient pas, dont une icône chargée depuis Google.

Preuves : `docs/m04_checks.md`, `tests/test_dashboard.py`, `docs/screenshots/`.

## M05 — Présenter le simulateur d'allocation

**Quel est le problème résolu ?** Partager une offre fictive entre des secteurs qui demandent plus que disponible, en respectant des minima. On minimise la somme des déficits pondérés avec un programme linéaire (SciPy, solveur HiGHS).

**Pourquoi ne pas écrire un simple tri par poids ?** Pour ce problème, un algorithme glouton donne le même optimum, et les tests s'en servent comme contrôle. Le programme linéaire reste préférable pour ajouter plus tard des contraintes. OR-Tools aurait ajouté une dépendance sans besoin.

**À quoi sert la référence proportionnelle ?** À montrer ce que changent les poids. Sur la démo, les deux plans manquent 25 000 m³ ; l'optimum ne crée pas d'eau, il déplace le manque vers l'agriculture.

**Que se passe-t-il à poids égaux ?** Plusieurs solutions sont optimales. Le partage est alors proportionnel, sinon l'ordre de la liste déciderait à la place de l'utilisateur.

**Et si les minima dépassent l'offre ?** Le scénario est déclaré infaisable avec la raison ; aucun chiffre n'est proposé.

**Est-ce utilisable en exploitation ?** Non. Demandes, poids et offre sont hypothétiques ; pertes, réseau, stockage et droits d'eau ne sont pas modélisés.

Preuves : `docs/m05_checks.md`, `tests/test_solver.py`, `tests/test_scenario_app.py`.

## M06 — Recette et reproductibilité

**Comment prouvez-vous que le projet se relance ?** Dans un dossier vide avec un environnement neuf, une commande reconstruit les tables à partir des fichiers d'origine, les compare aux empreintes enregistrées et lance les tests.

**Qu'est-ce qui a échoué ?** Des rapports contiennent leur heure de génération et les empreintes la couvraient. Les valeurs étaient identiques mais la version différait. J'ai restauré uniquement ces dates, à condition que tout le reste corresponde exactement.

**Est-ce tricher ?** La date restaurée est celle de la version publiée, c'est documenté, et toute autre différence fait échouer le script. La meilleure solution pour une prochaine version est d'exclure les horodatages des empreintes.

**Limites ?** Windows seulement, pas d'intégration continue, données à fournir à part.

## Intégration continue et qualité

**Que vérifie GitHub à chaque push ?** L'installation depuis le fichier de versions figées, les dépendances, Ruff, les tests et la démo fictive, sous Windows.

**Qu'est-ce qui n'est pas vérifié ?** Les tests qui ont besoin des données, absentes du dépôt, et la reconstruction complète. Linux n'est pas testé.

**Pourquoi Ruff avec peu de règles ?** Les règles d'erreur détectent les vrais défauts. Des réécritures de style auraient modifié des fichiers couverts par des empreintes.


## V07-01 — Mailles du bassin

- HydroBASINS donne les limites ; pyshp les lit sans la pile cartographique GDAL (alternative : GeoPandas, plus lourde).
- **Pourquoi 9 points ?** La grille météo fait 0,5° × 0,625° : davantage de points dans une maille répéteraient la même valeur.
- **Limite :** chaque maille moyenne environ 3 300 km², relief compris.


## V07-02 — Séries des 9 mailles

- **Comment vérifier l'alignement de la grille ?** La maille contenant Marrakech redonne exactement les valeurs du fichier d'origine.
- **9 mailles = 9 fois plus de données pour le modèle ?** Non : les mailles voisines sont très liées, l'information indépendante augmente peu.


## V07-03 — Validation spatiale

- **Maille exclue :** le modèle apprend sur 8 mailles et prédit la 9e.
- **Résultat à savoir dire :** Ridge a une erreur moyenne plus faible, mais la persistance détecte plus de mois secs (44 contre 24 sur 90).
- **Pourquoi ce n'est pas un test indépendant ?** La période 2022–2024 était déjà vue et les mailles voisines se ressemblent.


## V09-02 — API

- **Pourquoi FastAPI ?** Validation des entrées et description OpenAPI automatiques ; l'application Streamlit reste indépendante.
- **Pourquoi pas de base de données encore ?** Les fichiers suffisent à ce volume ; la base reste prévue (V09-01).
- **Limite :** aucune authentification, usage local seulement.


## V09-01 — PostGIS

- **Pourquoi PostGIS ?** Requêtes spatiales (quelle maille contient un point) et contraintes d'intégrité.
- **Pourquoi Docker ?** Rien à installer sur Windows ; l'environnement se recrée avec un fichier.
- **Limite :** les fichiers restent la référence ; la base en est une copie chargée.


## V09-03 — Interface, API et base

- **Pourquoi pas de repli automatique vers les fichiers ?** Une panne doit se voir ; sinon on ne sait plus d'où viennent les chiffres.
- **Que contiennent les journaux ?** Chemin, code, durée, source ; jamais le mot de passe ni le contenu des requêtes.


## V09-04 — Protections

- **Qu'est-ce qui prouve une sauvegarde ?** Une restauration comparée table par table.
- **L'API est-elle prête pour Internet ?** Non : pas de HTTPS ni de comptes utilisateurs.


## V10-01/02 — Recherche et outils

- **Pourquoi BM25 et pas des embeddings ?** Petit corpus, résultat explicable, aucun modèle à télécharger.
- **Pourquoi des outils fixes ?** Les chiffres viennent des mêmes fonctions que l'application ; l'assistant ne calcule ni n'invente.


## V10-03/04 — Assistant

- **Est-ce une IA générative ?** Non : des règles choisissent un outil, LangGraph enchaîne les étapes.
- **Que veut dire 14/15 ?** Bon choix d'outil ou bonne abstention, pas la qualité du texte trouvé.


## V08 — Télédétection

- **NDVI, NDWI, MNDWI :** rapports entre deux bandes pour la végétation et l'eau.
- **Pourquoi pas de volume à partir de la surface ?** Il faudrait la courbe hauteur-surface-volume du barrage.
- **Résultat à expliquer :** NDWI et MNDWI divergent en août ; la mesure dépend de la méthode.
