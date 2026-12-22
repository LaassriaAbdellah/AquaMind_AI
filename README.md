# AquaMind AI — dossier de lancement pour Codex

M05 est techniquement terminée : le dashboard Streamlit suit les données préparées et compare des scénarios d'allocation fictifs. Validation du jalon et publication manuelle en attente ; M06 non commencée. Dernière publication confirmée : M04 sur `master`, commit `60b55ded8e066d58e5618a35325929fb4dfa5f75`. Voir [PROGRESS.md](PROGRESS.md).

## Pour commencer
1. Extraire tout le ZIP dans un nouveau dossier local `AquaMind_AI` (ne pas écraser un dépôt existant).
2. Ouvrir ce dossier dans Codex, ou dans VS Code avec Codex.
3. Donner à Codex le message ci-dessous.

> Lis intégralement AGENTS.md, ROADMAP.md et PROGRESS.md. Inspecte le dossier existant et réutilise les preuves avant modification. Réalise autonomement les tâches du jalon autorisé, sauf restriction explicite de l'utilisateur. Documente chaque tâche, ses tests essentiels et ses limites ; actualise PROGRESS.md et INTERVIEW_PREPARATION.md. Arrête-toi en fin de jalon pour validation et commit/push manuels. Attends l'autorisation avant le jalon suivant. Ne crée aucune donnée ni métrique fictive présentée comme réelle.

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

Les sections par étape conservent leur contexte historique et leurs commandes. L'état courant figure en tête et dans la clôture M03 ; les anciens points d'arrêt par tâche sont remplacés par la validation en fin de jalon définie dans AGENTS.md.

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

See [schema](docs/data_contracts.md) and [M02-03 results](docs/m02_03_checks.md). M02-03 and the M02 closure are approved with reservations. M02 was committed and pushed by the user.

## M02 closure and frozen ML handoff — M02-04

**GO with scientific reservations**, 4/4 M02 tasks; closure and successful publication confirmed by the user on `master`, commit `416205d1591922aed7cddb0f48636a515ec7e139`. M03-01/02 are approved; the authorized final test evaluation is delivered below. M03-04 requires separate approval.

Verify the existing freeze without rerunning pytest or rewriting the dataset:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/verify_spi_release.py
```

Initial freeze was performed once with `--freeze --tests`: all release checks passed and the four selected pytest cases passed in 2.28 seconds. No full suite or bootstrap was rerun. Checks cover exact CSV reproduction, rainfall/SPI coherence, saved calibration, adversarial future inputs, missing outcomes, review reasons and preserved extremes. Each run archives a local JSON log under `artifacts/reports/spi3/release/`.

The [freeze manifest](docs/m02_freeze_manifest.json) records **M02-SPI3-v1**, the dataset/calibration identifiers, required local artifact and code hashes, runtime versions and pytest evidence. The verifier refuses differences without overwriting the freeze. Source hashes normalize Windows line endings; the dataset sidecar ignores only its generation timestamp. Preserve the referenced local data/calibration/reports together: rebuilding timestamped validation evidence from scratch can change the dataset version even if numerical scores match. No generated data is included in Git.

The 119 suspect rows comprise **84 calibration-warning only, 32 independent-confirmation only, and 3 with both**. Thus 87 finite February/March scores have fit warnings and 35 observations require confirmation, with three shared: 87 + 35 − 3 = 119. February 1981 adds one calibration warning but remains `missing`. A per-row explanation is saved in `artifacts/reports/spi3/release/quality_review.csv`. Neither a warning nor a confirmation request removes or changes a score; flags cannot become ML features or automatic evaluation exclusions.

The frozen data contains 528 months / 526 finite SPI. Calibration remains **1981–2010**, and extrema −2.940830 / +5.320033 are preserved. The future ML target remains **SPI-3(t+1)**, with splits by target month 2011–2018 / 2019–2021 / 2022–2024. Lagging, availability checks, supervised data and models belong to M03 after explicit authorization. Extreme probabilities remain scientifically uncertain and independently unconfirmed.

See [final checks and limitations](docs/m02_04_checks.md), [historical manual publication plan](docs/m02_release_plan.md), and [M02 commit file list](docs/m02_commit_files.txt). Publication is confirmed; the user's separate authorization covers M03-01 only.

## Retrospective supervised dataset — M03-01

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.features.supervised --retrospective
.\.venv\Scripts\python.exe -m pytest -q tests/test_supervised.py
```

The user approved a theoretical month-end cutoff because actual NASA publication dates are unknown. `nominal_issue_date` is explicitly hypothetical; `actual_issue_date` stays blank and operational availability is not validated. This dataset is for a retrospective backtest, not a record of historical live forecasts.

The pure builder aligns observed month t with **SPI-3(t+1)**. Its explicit ten-column `FEATURES` list contains SPI/rainfall at t/t−1/t−2, trailing rainfall at t, a monthly rain anomaly relative to **1981–2010 only**, and target-month sine/cosine. The dataset step itself fits no ML model, scaler or imputer; train-only scaling is added by M03-02 below. Quality/review flags and target-derived fields are excluded from X and never used to remove difficult target dates.

Target-month splits yield **96 train rows (2011–2018), 36 validation rows (2019–2021), 36 test rows (2022–2024)**, with no missing X/y or exclusions within those periods. Reference observations supply past context, not training targets. Source gaps remain explicit before shifts; missing target/feature candidates are documented separately.

Outputs: `data/processed/supervised_monthly.csv` and `supervised_train.csv`, `supervised_validation.csv`, `supervised_test.csv`. Reports under `artifacts/reports/supervised/` include all candidate dates/reasons, fixed monthly rain means, split counts/intervals and a content manifest. The versionable [dataset/test manifest](docs/m03_01_dataset_manifest.json) fixes feature specification and hashes before model fitting. Identical files are reused; changed sealed outputs are refused. Test labels remain physically accessible, so the content seal does not replace discipline against test-based model selection.

Version **supervised-spi3-v1-d3f4efae90e800f3**. Five targeted tests passed in 3.91 s; actual exports and a second identical generation passed chronology, disjointness, source-integrity and nullable-availability checks. No M02 tests or bootstrap were rerun, no new dependency installed and no Git mutation performed. The source extremes and scientific reservations remain intact.

See [M03-01 objectives, method and actual results](docs/m03_01_checks.md). M03-01 is approved; the following steps document selection and its separately authorized final evaluation.

## Baselines and Ridge selection on validation — M03-02

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.models.selection
.\.venv\Scripts\python.exe -m pytest -q tests/test_model_selection.py
```

The fixed protocol in `configs/training.json` compares persistence, monthly training-target climatology and Ridge with alpha 1/10/100. Each fit uses **96 training targets (2011–2018)**; StandardScaler learns on train only, in a pipeline with deterministic SVD Ridge. All candidates predict the same **36 validation targets (2019–2021)**. No imputation, new feature search, more complex family or train+validation refit. Primary criterion is MAE, with RMSE complementary; no test metrics are computed.

| Candidate | Validation MAE | Validation RMSE |
|---|---:|---:|
| Persistence | 0.979824 | 1.238291 |
| Monthly train climatology | 1.021298 | 1.320394 |
| **Ridge alpha=1** | **0.724211** | **0.947972** |
| Ridge alpha=10 | 0.724357 | 0.951300 |
| Ridge alpha=100 | 0.776310 | 1.037313 |

Ridge alpha=1 is selected for the next authorized evaluation, with **26.1% lower validation MAE** than persistence. Alpha=10 is virtually tied (MAE difference 0.000146); the predefined exact-minimum criterion determines the choice, not evidence of a reliably optimal penalty. These validation gains are not test results or evidence that overfitting is eliminated. Serial dependence, small sample size and the approved hypothetical availability convention remain limitations.

The loader parses only train/validation; test bytes are hashed for integrity before/after without loading features/labels or making predictions. The [selection decision](docs/m03_02_selection.json) fixes configuration/code/data hashes, candidate scores and alpha before test evaluation. Local reports under `artifacts/reports/model_selection/` contain metrics, validation predictions, fit diagnostics and an offline validation chart. No production estimator/inference interface is delivered yet.

Five targeted tests passed in **8.66 s**, including an end-to-end test sentinel that cannot be parsed as CSV, and fitted-scaler invariance to validation mutations. A second actual run reproduced the same decision/metrics; all scalers saw exactly 96 rows and the test hash stayed unchanged. No earlier suite, ETL or bootstrap was rerun.

See [protocol, results and limits](docs/m03_02_checks.md). M03-02 is approved. Its selection decision is unchanged; final results from the separately authorized M03-03 are below.

## Final test and scientific diagnostics — M03-03

The first authorized evaluation was performed once with `--evaluate`. To regenerate reports from its immutable prediction cache:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.models.evaluation
.\.venv\Scripts\python.exe -m pytest -q tests/test_final_evaluation.py
```

Frozen Ridge alpha=1 and both baselines use the **same 36 test targets (2022–2024)**. All fits/scaling remain train-only (96 targets, 2011–2018), with no new search, threshold tuning, train+validation refit or exclusions. The receipt/cache has one evaluation; replay never refits or reloads test labels.

| Method | Test MAE | Test RMSE | Bias (predicted−observed) |
|---|---:|---:|---:|
| Persistence | 0.964570 | 1.345156 | −0.011231 |
| Monthly train climatology | 1.075953 | 1.460914 | +0.302288 |
| **Ridge alpha=1** | **0.644916** | **0.850455** | **+0.114289** |

Ridge lowers test MAE by **33.1% vs persistence**, but detects only **2/8 dry months** at SPI <=−1: recall **25%**, F1 **0.40**, with six misses and no false alerts. Precision 100% reflects only two predictions, not a calibrated guarantee. Persistence has the same recall with six false alerts; climatology predicts no drought. Ridge's dry-month bias is **+0.771**, understating drought severity.

Extreme amplitudes remain difficult: August 2023 observed +5.320 is predicted +2.871; January 2024 observed −2.684 is predicted −1.398. Persistence is better on those two individual extremes. One date, September 2023, accounts for **34.4% of the total absolute-error reduction** vs persistence. Aggregate improvement therefore does not establish uniformly reliable drought or extreme forecasting.

All quality flags are post-hoc diagnostics, never predictors or exclusions. Within the 36 test targets, 11 suspect targets account for **60.4%** of Ridge's squared error; five requiring confirmation account for **54.9%**, with overlapping subgroups. These are error contributions/associations, not causal estimates of bad-data influence. Only three test years, serial dependence, uncertain Gamma tails and unknown real publication dates remain limitations. No validated prediction interval or probability is supplied.

See [complete metrics, confusion, bias, extremes, seasonal and quality analysis](docs/m03_03_checks.md), [frozen result/receipt](docs/m03_03_test_result.json), and local `artifacts/reports/final_evaluation/index.html` for four offline figures and per-date CSV diagnostics. Five targeted tests passed in **4.50 s**; report replay with the fitter disabled and cache-only CSV reading passed, preserving the original prediction checksum. No previous suite or ETL was repeated.

Ridge remains recommended as a **retrospective continuous SPI estimator**, with weak drought sensitivity explicitly disclosed. M03-03 is approved with scientific reservations; the frozen interface is delivered below.

## Frozen inference and M03 handoff — M03-04

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/verify_model_release.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_inference.py
```

The verifier packages **archived parameters without fitting**, checks equivalence to saved validation predictions and exports the existing 36 test predictions to `data/processed/forecast.csv`. It guards against fitting and supervised train/test CSV parsing. Requires existing local M02/M03 artifacts; it does not rebuild training or reevaluate test. To reuse the model and export only, run `.\.venv\Scripts\python.exe -m aquamind.models.inference`; `--package` explicitly reads archived fit diagnostics first.

The portable artifact [configs/frozen_model.json](configs/frozen_model.json) contains saved means/scales, coefficients/intercept, ordered features, fixed rain reference, calibration and provenance. Runtime copy: `artifacts/models/frozen_model.json`. Model version **ridge-spi3-v1-3f7de4725c538d6d**. Python API:

```python
from pathlib import Path
import pandas as pd
from aquamind.models.inference import load_model, predict

model = load_model(Path("configs/frozen_model.json"))
rows = pd.read_csv("data/processed/supervised_validation.csv", keep_default_na=False)
predicted_spi = predict(rows, model)
```

Only ten allowlisted X columns are used. The caller supplies features built with the unchanged M03-01 recipe, plus grid/date metadata. Missing or invalid inputs raise `ValueError`; display unavailable rather than impute a score. These checks cannot verify actual publication availability. No clipping, probability, interval, retraining or test optimization is introduced.

The forecast table is **retrospective**: actual `issue_date` blank, theoretical `nominal_issue_date`, one-month horizon, archived `spi3_pred`, model/data/calibration IDs and post-hoc quality context. Last source date **2024-12-31**; last archived target **2024-12-01** from November features. This is historical output, not a current feed. No future observation or additional prediction is fabricated.

Five new tests passed in **3.18 s**. Guarded release verification passed: exact equivalence on all 36 validation predictions (max difference **0.0**), exact cached test export, reloadable JSON, original calibration/test/cache unchanged, test evaluation count still **one**. Prior test results are reused: 20 targeted tests across M03, not a newly rerun full suite. See [M03-04 evidence](docs/m03_04_checks.md), [release fingerprints](docs/m03_04_release.json), [model card](docs/model_card.md) and [manual publication plan](docs/m03_release_plan.md).

**M03 technical GO, 4/4 tasks**, with the drought-recall, extreme-value, small-sample and availability reservations above. Await milestone validation and manual commit/push confirmation. M04 requires separate authorization and has not started. AGENTS now defaults to autonomous execution within each authorized milestone, complete project/interview documentation and manual validation/publication at milestone end.

M03 was subsequently approved and published by the user (commit `12492eb`); M04 is delivered below.

## Dashboard — M04

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_dashboard.py
```

Open http://localhost:8501. The application works offline and needs the prepared tables from M01–M03. It refuses any file whose fingerprint differs from the validated version.

![Drought screen of the running application](docs/screenshots/drought.png)

| Screen | Content |
|---|---|
| Vue d'ensemble | Latest indicators, dam totals, model reliability, sources and dates |
| Sécheresse | SPI-3 and rainfall history, retrospective 2022–2024 forecast, metrics and limitations |
| Barrages | Five dams, August–November 2026, with 8 November left empty |
| Qualité, carte et export | Quality counts, the single weather point, sourced CSV exports |

The model misses six of eight dry months in the test, so it is not a warning system. Weather ends on 31 December 2024 and no current forecast is shown. Design, checks and limitations: [M04 evidence](docs/m04_checks.md).

## Allocation scenarios — M05

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/run_scenario.py
```

**Fictional inputs only.** The dashboard screen "Scénarios d'allocation" and this command compare a proportional reference with a weighted optimum under the same supply, demands and minima, and export CSV or JSON. It works without the prepared data. Weights express a user choice, not an official rule; losses and network constraints are not modelled. See [M05 evidence](docs/m05_checks.md).
