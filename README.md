# AquaMind AI — dossier de lancement pour Codex

M02 est clôturée et approuvée avec réserves scientifiques ; sa publication reste à effectuer. La tentative autorisée de l'agent est bloquée par les permissions en lecture seule de `.git`. Les données et le SPI-3 sont préparés ; modèles ML, dashboard et simulateur restent à réaliser. Voir [PROGRESS.md](PROGRESS.md) pour l'état courant.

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

Cette commande recrée `docs/input_inventory.json` : tailles, SHA-256, effectifs CSV et intégrité ZIP/XML des XLSX. Elle ne remplace pas la validation métier M01. Cet inventaire M00 est désormais une référence conservée : ne pas le régénérer pour préparer les copies brutes. Les données sont exclues de Git par précaution ; leur provenance et leurs licences figurent dans `inputs/README_dataset.md`. Le premier commit et push GitHub ont été confirmés par l'utilisateur ; toutes les opérations Git modificatrices restent manuelles.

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

The M00 environment/configuration foundation is validated and its first commit/push confirmed by the user. See [M00 closure](docs/m00_04_checks.md), [data provenance](docs/data_sources.md) and the historical [first commit/push plan](docs/m00_release_plan.md). Local data is required for the integrity check; it is excluded from publication. Git/GitHub mutations are reserved to the user. M01 is approved/published; SPI is implemented in M02 below. Trained models and the application remain future work.

## Prepare supplied raw datasets — M01-01

From the repository root:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.data.prepare_raw
.\.venv\Scripts\python.exe -m pytest -q tests/test_prepare_raw.py
```

This offline command uses the existing `docs/input_inventory.json`. Each supplied file is copied unchanged from `inputs/` to `data/raw/`, preserving relative names and folders. Sizes and SHA-256 hashes must match the M00 reference. An identical destination is reused; a different existing file causes an error and is never overwritten. All input/existing-copy hashes are checked before copying. No network or new dependency is needed.

Outputs: `data/raw/manifest.json` (file metadata and copy/read status) and `data/interim/source_registry.csv` (nine file records with URLs, declared licenses, dates, coverage and hashes). These derived metadata files are regenerated on rerun; raw source copies are not replaced. `access_date` records the documented M00 local inspection; unknown upstream download dates and versions remain unknown. XLSX coverage months come from documented source filenames pending cell-date reconciliation in M01-03.

CSV counts are reused from M00 only after full-byte hash equality, with headers/first records read from the copies. XLSX cells are opened with openpyxl in read-only mode using a bounded preview; this is not a full reconciliation against the adapted dam CSV. No normalisation, imputation or merging occurs here. Copies, manifest and registry remain locally ignored by Git. See [M01-01 evidence](docs/m01_01_checks.md).

## Normalize daily NASA weather — M01-02

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.data.weather
.\.venv\Scripts\python.exe -m pytest -q tests/test_weather.py tests/test_contracts.py
```

Inputs are the two unchanged NASA CSV copies under `data/raw/`; hashes must match M00. The command produces `data/interim/climate_daily.csv` and `artifacts/reports/weather_normalization.json`. It converts strict YYYYMMDD dates to ISO calendar days in LST and numeric columns to real values; units already match the supplied notice, so no scaling/conversion factor is applied. The written CSV is read back and checked against the in-memory output and daily contract.

Exact duplicate source rows are removed and counted; conflicting duplicate dates and invalid dates stop processing. Blank values, -999, invalid numeric strings and nonfinite values become null and are recorded in `quality_notes` and the report. Suspicious finite values are preserved and flagged. No interpolation, statistical outlier fitting, scaling or imputation is used.

Core rain/temperature come from the long 1981–2024 source wherever its date exists, including null values; the shorter source supplies five extra variables. Both sources' common values are compared on matching dates (absolute tolerance 1e-8); disagreements are reported and marked suspect, without averaging. Only dates absent entirely from the long source may use the short source's core observations. Missing calendar days are explicit null rows.

The result has 16,071 unique days for the single Marrakech grid point, not 16,071 monthly ML samples. Extra variables are absent before 2000; this is recorded as `optional_data_status=not_provided`. It is a daily input table for later aggregation and feature engineering, not yet the supervised SPI-3(t+1) dataset. See [contracts](docs/data_contracts.md) and [M01-02 results](docs/m01_02_checks.md). Wait for approval before normalizing dams (M01-03).

## Normalize dam observations — M01-03

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.data.dams
.\.venv\Scripts\python.exe -m pytest -q tests/test_dams.py tests/test_contracts.py
```

The command reads the unchanged raw dam CSV, `data/interim/source_registry.csv` and the explicit source-name/ID mapping in `configs/dams.toml`. Raw CSV/XLSX hashes and source-file month membership are checked. Previous XLSX read evidence is reused; this command does not re-extract or compare all spreadsheet cells.

Output: `data/interim/dam_observation.csv`, 605 rows with stable IDs, original labels, ISO dates, unchanged published measurements and provenance. Capacity/reserve remain in **million m³**, filling in **%**. Recalculated filling and the absolute error in percentage points are additional audit fields; they never replace published filling or fill missing values. Tolerance is 0.01 percentage point.

Exact duplicate source records may be removed and counted; ambiguous date/dam duplicates, invalid dates, unknown names and invalid source references stop processing. Missing or invalid numeric values stay null with a flag. Nonpositive capacity, negative/excess reserve, filling outside [0,100], varying capacity and rate disagreement are retained and flagged for review. No imputation or clipping. The exported CSV is read back and validated.

`artifacts/reports/dam_normalization.json` records missing dates by dam, counts, anomalies, source hashes and output hash. November 8, 2026 is absent for all five dams and stays absent; no invented row or volume. See [M01-03 evidence](docs/m01_03_checks.md). These four months support descriptive monitoring, not reliable reservoir-volume forecasts. M01-04 (QA/EDA) awaits approval.

## Monthly aggregation and EDA — M01-04

Core analysis, without Jupyter dependencies:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.data.eda
.\.venv\Scripts\python.exe -m pytest -q tests/test_eda.py
```

Outputs: `data/processed/climate_monthly.csv` (528 complete months, 1981–2024); `artifacts/reports/eda/` contains the interactive offline HTML report (`index.html`), four Plotly figures with a shared local JavaScript bundle, descriptive-statistics CSVs, `summary.json` and `data_quality.json`. Figures cover annual variability, reference seasonality, availability and dam reserves. Prepared inputs must match their normalization-report hashes. No raw ingestion or normalization is rerun.

Monthly rain is a sum and monthly temperature a mean, each requiring every expected calendar day; invalid/missing daily values make that variable's monthly aggregate null. Rain/temperature valid counts, coverage and separate quality flags prevent a missing temperature from invalidating complete rain for SPI. Entire absent and partial boundary months remain explicit. Annual summaries require 12 complete months; annual mean temperature is weighted by days. No rolling SPI or gamma fit is performed in this phase.

### Notebook for the PFE presentation

Optional development/presentation dependencies are separate from the MVP runtime:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.lock
.\.venv\Scripts\python.exe -X utf8 scripts/run_eda_notebook.py
```

Open `notebooks/01_data_quality_and_eda.ipynb` in VS Code with its Jupyter extension and select `.venv/Scripts/python.exe`. The notebook source is clean (no embedded outputs/data). For the already executed presentation, open `artifacts/reports/eda/01_data_quality_and_eda.executed.ipynb`: all 10 code cells were executed using the venv kernel. The runner uses a temporary local kernel definition and stores runtime files only under ignored `artifacts/`. Notebook display uses the Plotly MIME renderer; no CDN is needed for the HTML export.

`requirements-notebook.txt` lists the three direct notebook tools; its lock pins 25 additional distributions and includes the unchanged runtime lock. nbformat validates notebook structure, nbclient executes cells and ipykernel provides the Python kernel. This tooling is optional for the app and avoids installing a complete Jupyter server. `scripts/create_eda_notebook.py` records how the initial source notebook was built; it refuses to replace an existing notebook.

M01 results: mean annual rain **279.9 mm**, **88.4%** of reference rain in October–April, descriptive temperature slope **+0.307 °C/decade**, and combined observed reserves decreasing from **172.358 to 164.921 Mm³** over August–November 2026. These are descriptive results, not causal/significance claims or model performance. Full-period EDA does not authorize tuning on test years. See [M01 closure and evidence](docs/m01_04_checks.md) and [manual publication plan](docs/m01_release_plan.md). Await user approval of the phase before manual commit/push; M02 requires separate authorization.

## SPI-3 implementation — M02-01

M01 validation and successful GitHub publication have been confirmed by the user. M02-01 is approved; M02-02 diagnostics are available below. Further steps require explicit approval.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.features.spi
.\.venv\Scripts\python.exe -m pytest -q tests/test_spi.py
```

The module verifies `climate_monthly.csv` against the M01 EDA hash, computes trailing three-month rainfall and fits 12 Gamma distributions on positive reference accumulations (1981–2010 only, fixed location zero). An empirical zero mass is included before conversion to standard-normal quantiles. `fit_spi3` and `transform_spi3` are separate: transforming observations never refits. Missing months/coverage invalidate the corresponding three-month windows without filling.

Local review outputs under `artifacts/reports/spi3/`: `calibration.json` (parameters, valid/positive/zero counts, method, software version, reference-data fingerprint and calibration ID), `implementation_values.csv` and `implementation_summary.json`. Calibration is saved/reloaded and yields identical results. No new dependency is required. The final `drought_monthly.csv` and drought classes are generated by M02-03 below.

Current calculation: 526 finite SPI-3 values from 528 months; January/February 1981 remain missing. Reference fits use 29 accumulations for January/February, 30 for other ending months. No reference three-month zero and no numerical clipping occurred in these inputs. The computed range −2.941 to +5.320 is preserved; the M02-02 review below documents its substantial tail uncertainty.

See [calculations and interview explanation](docs/spi3_method.md) and [M02-01 evidence](docs/m02_01_checks.md). Historical reference-period scores are retrospective indices, not operational historical predictions. No predictive probability, confidence interval or ML performance is claimed.

## SPI-3 climatology diagnostics — M02-02

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.features.spi_validation
.\.venv\Scripts\python.exe -m pytest -q tests/test_spi_validation.py
```

The offline module keeps calibration 1981–2010 and all existing scores unchanged. It checks twelve Gamma fits using descriptive KS distances, Anderson–Darling with 499 parametric bootstrap replicates per month (unknown parameters refitted), and Holm correction. Statistical simulations are explicitly labelled and separate from observations. Outputs under `artifacts/reports/spi3/validation/`: `index.html`, four interactive HTML figures with local JavaScript, `gamma_diagnostics.csv`, and `summary.json`. No new dependency or Jupyter installation is required.

February and March raise unadjusted 5% alerts; none reject after Holm (minimum adjusted p=0.144). This does not certify tail adequacy with only 29/30 reference years. The January 1995 minimum corresponds to 11.35 mm over three months. The August 2023 maximum corresponds to 123.08 mm, including 101.74 mm on June 27: far above the summer-reference maximum of 32.80 mm. Raw exports reproduce the totals but are not independent meteorological validation; no validated return period is claimed. See [M02-02 evidence and methodological limits](docs/m02_02_checks.md). M02-02 is approved with these scientific reservations.

## Final monthly drought table — M02-03

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.features.drought
.\.venv\Scripts\python.exe -m pytest -q tests/test_drought.py
```

Requires existing M01 monthly input and M02-01/02 artifacts; does not rerun ingestion, fitting or bootstrap. Writes `data/processed/drought_monthly.csv` and `drought_monthly.metadata.json`, with content/provenance version, input/output hashes, source records, frozen calibration 1981–2010, units and explicit class/review rules. CSV needs no Parquet dependency. Generated data stays local under the existing Git exclusions.

The table has 528 months (1981–2024), 526 finite SPI scores and two expected initial missing scores. Seven classes use unrounded SPI, with monthly drought indicator `SPI <= -1`: 77 months, not independent drought events. Missing SPI keeps a null class and nullable drought indicator. Use `read_drought_monthly` for CSV round trips preserving these nulls.

Quality counts: 407 `ok`, 119 `suspect`, two `missing`. Thirty-five observations require independent confirmation because of absolute SPI >=2, a cumulative value outside the calendar-month reference range, or the reviewed June 27, 2023 rainfall in their window. February/March fit alerts remain separate calibration warnings. Scores and labels are retained, including −2.940830 (January 1995) and +5.320033 (August 2023). Quality/review flags are retrospective metadata, not ML features or automatic exclusion rules. No independent confirmation or extreme return period is claimed.

See [schema](docs/data_contracts.md) and [M02-03 results](docs/m02_03_checks.md). M02-03 is approved with reservations. The M02-04 closure below is awaiting user acceptance. No commit or push is executed by the agent.

## M02 closure and frozen ML handoff — M02-04

**GO with scientific reservations**, 4/4 M02 tasks; closure approved by the user. Publication remains pending: the agent's explicitly authorized staging attempt failed because `.git/index.lock` could not be created (permission denied). M03 is not started.

Verify the existing freeze without rerunning pytest or rewriting the dataset:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/verify_spi_release.py
```

Initial freeze was performed once with `--freeze --tests`: all release checks passed and the four selected pytest cases passed in 2.28 seconds. No full suite or bootstrap was rerun. Checks cover exact CSV reproduction, rainfall/SPI coherence, saved calibration, adversarial future inputs, missing outcomes, review reasons and preserved extremes. Each run archives a local JSON log under `artifacts/reports/spi3/release/`.

The [freeze manifest](docs/m02_freeze_manifest.json) records **M02-SPI3-v1**, the dataset/calibration identifiers, required local artifact and code hashes, runtime versions and pytest evidence. The verifier refuses differences without overwriting the freeze. Source hashes normalize Windows line endings; the dataset sidecar ignores only its generation timestamp. Preserve the referenced local data/calibration/reports together: rebuilding timestamped validation evidence from scratch can change the dataset version even if numerical scores match. No generated data is included in Git.

The 119 suspect rows comprise **84 calibration-warning only, 32 independent-confirmation only, and 3 with both**. Thus 87 finite February/March scores have fit warnings and 35 observations require confirmation, with three shared: 87 + 35 − 3 = 119. February 1981 adds one calibration warning but remains `missing`. A per-row explanation is saved in `artifacts/reports/spi3/release/quality_review.csv`. Neither a warning nor a confirmation request removes or changes a score; flags cannot become ML features or automatic evaluation exclusions.

The frozen data contains 528 months / 526 finite SPI. Calibration remains **1981–2010**, and extrema −2.940830 / +5.320033 are preserved. The future ML target remains **SPI-3(t+1)**, with splits by target month 2011–2018 / 2019–2021 / 2022–2024. Lagging, availability checks, supervised data and models belong to M03 after explicit authorization. Extreme probabilities remain scientifically uncertain and independently unconfirmed.

See [final checks and limitations](docs/m02_04_checks.md), [manual commit/push instructions](docs/m02_release_plan.md), and [exact commit file list](docs/m02_commit_files.txt). Await confirmation of successful commit and push from the VS Code terminal. Starting M03 requires a separate explicit instruction.
