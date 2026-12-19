# Instructions de développement — AquaMind AI

## Mission et ordre de lecture
Ce dépôt concerne AquaMind AI, un prototype d'aide à la décision hydrique au Maroc. Avant d'écrire du code, lire ROADMAP.md et PROGRESS.md en entier. Consulter docs/reference/Cahier_des_charges.pdf si nécessaire, ainsi que les notices de données. ROADMAP.md traduit le cahier des charges en étapes actionnables ; un conflit doit être documenté et clarifié, pas résolu silencieusement.

## Protocole obligatoire à chaque session
1. Inspecter les fichiers, les dépendances, l'état Git (s'il existe) et les tests précédents ; ne pas recommencer ni écraser le travail existant.
2. Vérifier PROGRESS.md contre les preuves dans le dépôt. Reprendre la première tâche non validée de la phase active dont les dépendances sont satisfaites.
3. Présenter brièvement le plan, puis marquer la tâche EN_COURS. Exécuter séquentiellement et de façon autonome toutes les tâches du jalon autorisé ; respecter toute restriction explicite de périmètre de l'utilisateur.
4. Implémenter avec des changements ciblés, lancer les tests pertinents et enregistrer les résultats réels dans PROGRESS.md. Si aucune exécution n'est possible, indiquer NON_TESTE ou BLOQUE, pas VALIDE.
5. Ne marquer VALIDE qu'après satisfaction de tous les critères d'acceptation de la tâche et présence de preuves reproductibles. Ne pas considérer une simple création de fichier comme validation scientifique.
6. Mettre à jour la tâche, les compteurs MVP/V1, les décisions, le journal append-only et la prochaine action à chaque tâche terminée et avant d'arrêter. Un défaut découvert dans une tâche validée entraîne sa réouverture avec justification.
7. À la fin d'une phase, vérifier toutes ses tâches et le critère de jalon ; faire un point d'arrêt avec bilan bref, résultats, blocages, décision GO/NO GO et prochaine phase. Attendre la validation manuelle du jalon et une autorisation avant la phase suivante ; aucune validation intermédiaire n'est requise par défaut.

## Règles non négociables
- Ne pas inventer données, dates, sources, résultats, métriques, précision ni captures. Signaler toute simulation par SCÉNARIO FICTIF, isolée des observations. Ne pas afficher le total de données téléchargées comme taille d'échantillon ML après agrégation.
- Les données NASA initiales décrivent une seule maille représentative de Marrakech ; ne pas prétendre couvrir tout le Maroc ou le bassin. Les fichiers de barrages couvrent seulement août à novembre 2026 ; suivre les observations, pas prédire les réserves de manière fiable dans le MVP.
- La cible est SPI-3(t+1), prévision de sécheresse météorologique. Le SPI n'est ni un pourcentage de remplissage ni une mesure de pénurie hydrique. Ajuster la climatologie sur 1981–2010 ; splits chronologiques par date de cible ; aucune utilisation de l'avenir dans les entrées, les transformations ou le réglage.
- Les performances doivent être comparées aux références simples sur les mêmes dates. Si le ML ne gagne pas, retenir honnêtement la baseline. Probabilités uniquement si calibrées et validées. Ne pas simuler un score pour la démo.
- Ne pas attribuer automatiquement un faible NDVI à la sécheresse ni convertir une surface d'eau en volume sans calibration. La présence d'une scène Sentinel dans un catalogue ne prouve pas l'accès aux bandes ou leur qualité.
- Pas de changement ni de publication externe, achat ou activation payante sans instruction explicite. Aucun compte externe obligatoire pour le MVP. Utiliser des exports officiels ; gérer les quotas et les erreurs sans contournement. Préserver les licences, attributions, données brutes et caches.
- Pas de secrets dans Git, logs, notebooks ni exemples. N'ajouter aucun service, bibliothèque lourde ou modèle profond sans besoin concret. Tests hors réseau par défaut.
- Les données pour l'allocation réelle (apports, prélèvements, demandes, règles, pertes) ne sont pas acquises. L'optimisation est un simulateur explicite ; aucune action sur une infrastructure réelle.
- Si l'utilisateur modifie le périmètre : noter la décision datée, le motif, les tâches touchées et les nouveaux critères. Ne pas changer rétroactivement les résultats.

## Organisation du code
Python 3.11 ou 3.12 selon runtime testé ; interfaces Python typées quand utile ; fonctions déterministes séparées de Streamlit ; tests pytest. Dépendances minimales et versionnées. Voir l'arborescence proposée dans ROADMAP.md. Préférer pathlib et chemins relatifs. Les commandes officielles retenues doivent être consignées dans README.md et reproduites depuis un environnement neuf.

## Compléments utilisateur — 18/12/2026
- Rôle : ingénieur logiciel senior et mentor technique. Livrer un prototype crédible, démontrable en entretien PFE et valorisable sur GitHub ; privilégier simplicité, rapidité et valeur métier.
- Lire intégralement AGENTS.md, ROADMAP.md, PROGRESS.md et README.md avant modification ; consulter le cahier des charges et les notices des entrées.
- Réutiliser l'existant et privilégier les noms anglais. Limiter les tests aux risques utiles : données, pipeline, fuite temporelle, baselines, métriques, cohérence des écrans et démonstration. Ne jamais sacrifier la validité scientifique ni la sécurité.
- Toute simplification de roadmap doit être justifiée et datée. Une modification majeure d'architecture, de périmètre ou un service payant nécessite une validation préalable.
- Ajouter une technologie seulement pour un besoin concret ; expliquer son rôle, ses alternatives, limites, valeur et impact sur le temps. Maintenir INTERVIEW_PREPARATION.md avec des explications et questions liées aux composants effectivement utilisés.
- Les opérations Git et GitHub sont exclusivement manuelles, réalisées par l'utilisateur selon la règle ci-dessous. L'agent peut inspecter leur état en lecture seule.
- Conserver les données brutes localement ; publier seulement les fichiers dont la redistribution est autorisée. Exclure secrets, environnements, caches et artefacts volumineux.
- Interface professionnelle avec statuts observation/prévision/estimation/simulation, sources, dates et unités. Documentation finale principalement en anglais, résultats réels, captures de l'application exécutée et pitch de 3–5 minutes.
- La validation technique VALIDE ne remplace pas l'approbation manuelle du jalon ni l'autorisation de commencer le jalon suivant.

## Git et GitHub — opérations réservées à l'utilisateur (18/12/2026)

Cette règle remplace toute instruction antérieure autorisant l'agent à initialiser, configurer, modifier ou publier un dépôt Git, y compris les autorisations de publication précédemment données dans la conversation.

- Ne jamais exécuter de commande Git qui modifie le dépôt, son index, sa configuration, ses références ou son historique, ni publier du code. Cela inclut notamment init, add, commit, push, fetch, pull, merge, rebase, checkout/switch, reset, stash, les changements de branches/tags/remotes et les écritures de configuration. Ne pas réaliser ces opérations indirectement via une API, un outil GitHub ou une écriture directe dans .git.
- Les inspections Git en lecture seule restent possibles si utiles. Les modifications ordinaires des fichiers du projet nécessaires au développement restent autorisées ; l'utilisateur les versionne personnellement depuis son terminal VS Code.
- Après chaque phase principale validée : présenter les fichiers créés/modifiés, proposer un message de commit professionnel en anglais et fournir les commandes Git exactes à exécuter manuellement, adaptées à l'état connu du dépôt. Préserver les contrôles des secrets, licences et exclusions ; ne jamais proposer un force push comme solution automatique.
- Attendre la confirmation utilisateur de la réussite du commit ET du push. En cas d'échec signalé, aider à le résoudre uniquement par explications et commandes manuelles.
- Après cette confirmation seulement, enregistrer le résultat réel de publication et l'identifiant du commit fourni dans PROGRESS.md. Si l'identifiant n'est pas communiqué, le signaler comme non fourni, sans l'inventer. Les mises à jour ordinaires de progression et décisions restent effectuées à chaque étape, sans prétendre que la publication a réussi.
- La réussite du commit/push ne vaut pas autorisation de commencer la phase suivante : attendre également la validation explicite de poursuite.

## Format du retour utilisateur
À chaque fin de session :
- Phase et tâche traitée ; état du jalon
- Fichiers créés/modifiés et fonctions livrées
- Tests réellement exécutés et résultats concrets
- Compteur MVP et V1 (tâches validées / total ; % indicatif)
- Blocages et limites, s'il y en a
- Prochaine action exacte issue de PROGRESS.md

Ne pas déclarer le projet achevé avant recette complète ; distinguer MVP validé, extensions terminées et fonctionnalités non réalisées.

## Exécution par jalon — décision utilisateur du 19/12/2026
Cette règle remplace les anciennes instructions imposant une validation manuelle après chaque tâche.
- Réaliser autonomement toutes les tâches du jalon autorisé, une tâche à la fois. Une restriction explicite de l'utilisateur à une tâche reste prioritaire.
- Documenter complètement chaque tâche dans les fichiers du projet : objectifs, méthode, choix, fonctions, résultats réels, commandes, tests et limites. Actualiser PROGRESS.md et INTERVIEW_PREPARATION.md.
- Conserver tests pertinents, rigueur scientifique, séparation temporelle, traçabilité et reproductibilité. Réutiliser les preuves existantes ; éviter les tests, analyses et opérations redondants.
- Communiquer brièvement sur les résultats utiles et blocages ; fournir le bilan complet en fin de jalon.
- Attendre la validation manuelle en fin de jalon ; présenter fichiers, message de commit anglais et commandes exactes. Commit/push exclusivement manuels par l'utilisateur. Attendre sa confirmation avant d'enregistrer la publication et une autorisation distincte avant le jalon suivant.
