# AquaMind AI — dossier de lancement pour Codex

Ce dossier initialise le projet, pas une application déjà réalisée.

## Pour commencer
1. Extraire tout le ZIP dans un nouveau dossier local `AquaMind_AI` (ne pas écraser un dépôt existant).
2. Ouvrir ce dossier dans Codex, ou dans VS Code avec Codex.
3. Donner à Codex le message ci-dessous.

> Lis intégralement AGENTS.md, ROADMAP.md et PROGRESS.md. Prends connaissance du cahier des charges dans docs/reference/ et du pack de données dans inputs/. Inspecte le dossier existant avant toute modification. Vérifie le registre, puis réalise uniquement la première tâche autorisée. Teste les résultats et mets à jour PROGRESS.md. Arrête-toi après chaque tâche et attends la validation explicite de l'utilisateur avant de poursuivre. Ne crée aucune donnée ni métrique fictive présentée comme réelle.

## Pour reprendre lors d'une prochaine session
> Lis AGENTS.md, ROADMAP.md, PROGRESS.md et l'état réel du dépôt. Reprends à la première tâche non validée de la phase active, sans refaire le travail déjà vérifié. Mets à jour PROGRESS.md et indique le prochain jalon.

## Contenu
- ROADMAP.md : vision, périmètre, contrat des données, plan de développement et critères.
- AGENTS.md : instructions permanentes pour l'agent de développement.
- PROGRESS.md : état initial de l'avancement, registre des tâches et journal.
- inputs/AquaMind_AI_Datasets_Verifies.zip : données NASA et barrages déjà téléchargées, métadonnées Sentinel, documentation.
- docs/reference/Cahier_des_charges.pdf : spécification détaillée de référence.

Le contenu de inputs/ doit être conservé intact ; les scripts créés par Codex liront ou extrairont les données dans data/raw/. Le pack de données ne contient pas les pixels Sentinel, ni les couches des catalogues seulement vérifiés.

## Inspection locale — M00-01

Les neuf fichiers du pack sont présents décompressés dans `inputs/` ; le ZIP annoncé est absent. Aucun téléchargement ni contrôle de son empreinte d'origine n'a été effectué.

Depuis la racine, avec Python 3.11 (bibliothèque standard uniquement) :

```powershell
python -X utf8 scripts/inspect_inputs.py
```

Cette commande recrée `docs/input_inventory.json` : tailles, SHA-256, effectifs CSV et intégrité ZIP/XML des XLSX. Elle ne remplace pas la validation métier M01. Les données sont exclues de Git par précaution ; leur provenance et leurs licences figurent dans `inputs/README_dataset.md`. Aucun distant GitHub n'est configuré.

## Installation — M00-02

Runtime tested: Windows, Python 3.11.0. Run from the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
```

The first installation requires package downloads (or a populated local cache).
Tests run offline. Explicit use of the virtual environment interpreter avoids PowerShell activation policy changes.
`requirements.txt` lists direct MVP dependencies; `requirements.lock` pins the resolved environment, including transitive dependencies and build tools. The editable package is installed separately so the lock contains no machine-specific local path. Other operating systems and Python versions have not yet been tested.

`src/aquamind/` contains the installable package; `tests/test_environment.py` checks its import and the MVP stack. No dashboard or prediction pipeline is implemented yet.

## MVP structure and contracts — M00-03

```text
configs/project.toml           # paths, pilot, SPI reference and target-month splits
src/aquamind/
  config.py                   # load_config, validate_config, project_path
  data/contracts.py           # first executable prepared-weather contract
  features/__init__.py        # SPI and temporal features, reserved for M02/M03
  models/__init__.py          # forecasting, reserved for M03
  scenarios/__init__.py       # allocation, reserved for M05
tests/                        # environment, configuration and contract checks
docs/data_contracts.md        # six MVP table schemas, units, keys and limitations
```

Validate configuration and run the offline checks:

```powershell
.\.venv\Scripts\python.exe -m aquamind.config
.\.venv\Scripts\python.exe -m pytest -q
```

Use `from aquamind.config import load_config, project_path` in future modules. `load_config()` reads the repository configuration; `project_path(config, "raw")` resolves `data/raw` from the repository root, independent of the shell directory. Validation creates no directories and reads no datasets.

`configs/project.toml` is the source for exact output paths. Daily prepared tables go to `data/interim/`, monthly SPI and predictions to `data/processed/`, model artifacts to `artifacts/models/`, reports/scenario exports to `artifacts/reports/`. These outputs will be created by their implementation steps. Source files in `inputs/` remain untouched. Streamlit `app/` will be added in M04; V1 modules are deferred.

Dates use ISO calendar days, with the first day representing a month. The reference is 1981–2010; ML target-month splits are 2011–2018 / 2019–2021 / 2022–2024. Forecast target is SPI-3(t+1). See [data contracts](docs/data_contracts.md) for all fields and scientific constraints. The first executable contract validates prepared daily weather only; other runtime validators follow their respective steps. Configuration/contract tests do not validate a fitted SPI or model.

## M00 milestone checks and local logs

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/verify_project.py
```

This quick offline command checks the isolated environment against all locked versions, loads the configuration and compares supplied input sizes/hashes to the existing inventory. It leaves source data and the inventory unchanged. Each invocation writes a new timestamped JSON log to `artifacts/reports/checks/` (UTC), with per-check results and a nonzero exit status on failure. Logs are local and ignored by Git.

After relevant code changes, add `--tests` to include pytest output in the same log. The M00-04 closure reuses the **11 passed** result from M00-03 because the tested modules were unchanged; it does not rerun installation or the full test suite.

The M00 environment/configuration foundation is technically ready; the data pipeline, SPI, trained models and application remain future work. See [M00 closure](docs/m00_04_checks.md), [data provenance](docs/data_sources.md) and the [first commit/push plan](docs/m00_release_plan.md). Local data is required for the integrity check; it is excluded from publication. Commit, push and M01 require explicit user approval.
