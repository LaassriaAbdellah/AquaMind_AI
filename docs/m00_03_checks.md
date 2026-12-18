# M00-03 — preuves du 18/12/2026

| Commande exécutée depuis la racine | Résultat final |
|---|---|
| `.\.venv\Scripts\python.exe -m aquamind.config` | PASS: MVP configuration valid (no data read or written) |
| `.\.venv\Scripts\python.exe -m pytest -q` | 11 passed in 3.01s |

Les contrôles couvrent le smoke test de l'environnement existant et les risques essentiels de cette étape : chemins indépendants du répertoire courant, sorties hors dépôt/dans inputs refusées, périodes ordonnées et non chevauchantes, dates de référence/splits conformes à la roadmap, premier contrat météo. Celui-ci accepte les valeurs manquantes correctement signalées sans modifier le DataFrame ; il rejette colonnes manquantes, clés dupliquées, date incorrecte, nombres sous forme de texte, manquants non signalés, sentinelle -999 et pluie négative non signalée.

Une première exécution donnait 9 passed in 6.47s. La revue a ensuite renforcé le rejet des sentinelles dans la table préparée et ajouté deux cas pertinents, d'où les 11 tests finaux. Les petites tables de test sont des fixtures fictives explicitement signalées, jamais exportées comme observations.

Contrôle des données brutes exécuté avec Python : lecture du registre `docs/input_inventory.json`, recalcul `hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()` et comparaison aux neuf empreintes enregistrées ; résultat : **PASS: 9 fichiers sources inchanges**. Aucun fichier source écrit par cette étape.

Livrables : configuration TOML complétée ; fonctions `load_config`, `validate_config`, `project_path` ; premier contrat exécutable `validate_climate_daily` ; quatre sous-packages MVP ; six schémas documentés dans `docs/data_contracts.md` ; README et préparation entretien actualisés. Pas de dépendance ajoutée, pas de module V1, pas de création anticipée de données préparées, pas de calcul SPI ni entraînement.

Limites : les tests de configuration n'établissent pas à eux seuls l'absence de fuite temporelle dans un pipeline non encore développé. Seul le contrat météo dispose d'un validateur à ce stade ; les contrôles métier et ceux des autres tables seront implémentés avec les tâches correspondantes. Environnement vérifié sous Windows/Python 3.11.0. Aucun commit/push. M00-04 n'a pas commencé.
