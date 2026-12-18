# M00-02 — résultats du 18/12/2026

Environnement neuf `.venv`, Windows, Python 3.11.0 ; pas d'accès aux packages globaux. Dépendances directes dans requirements.txt, ensemble résolu (49 distributions dont outils d'installation) dans requirements.lock ; aquamind-ai 0.1.0 installé séparément en mode éditable.

Commandes exécutées depuis la racine, résultats :

| Commande | Résultat |
|---|---|
| `python -m venv .venv` | Succès |
| `.\.venv\Scripts\python.exe -m pip install --disable-pip-version-check --retries 0 --timeout 20 -r requirements.txt setuptools==80.9.0` | Succès ; résolution initiale avant gel des versions directes |
| `.\.venv\Scripts\python.exe -m pip install --disable-pip-version-check --no-build-isolation --no-deps -e .` | aquamind-ai 0.1.0 construit et installé |
| `.\.venv\Scripts\python.exe -m pip check` | No broken requirements found. |
| `.\.venv\Scripts\python.exe -m pytest -q` | 1 passed in 4.58s ; import aquamind et modules MVP |
| `.\.venv\Scripts\python.exe -m pip install --disable-pip-version-check --no-index -r requirements.lock` | Succès ; toutes les versions déjà satisfaites, aucun téléchargement |

Le lock a été généré avec `pip freeze --all --exclude-editable`, sans chemin local, puis enregistré en UTF-8. Les empreintes SHA-256 des neuf entrées ont été comparées au registre M00-01 : toutes inchangées.

Contrôle Python supplémentaire : `sys.prefix != sys.base_prefix` confirmé ; `configs/project.toml` lu avec `tomllib`, latitude 31,6 confirmée. `git check-ignore .venv/pyvenv.cfg src/aquamind_ai.egg-info/PKG-INFO` confirme les deux exclusions. Il s'agit d'un contrôle de lecture, pas encore du contrat complet de configuration M00-03.

Le test couvre les imports, pas la validité scientifique ni l'interface. L'installation initiale a été réalisée dans un venv neuf ; le lock a été revérifié dans ce même environnement, sans seconde installation complète. Python 3.12 et les autres systèmes ne sont pas testés. Les dépendances transitives de Streamlit (dont pyarrow, starlette et uvicorn) sont installées par Streamlit ; aucune API métier V1 n'est implémentée.
