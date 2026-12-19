# M03-01 — Retrospective supervised SPI-3(t+1) dataset

19 December 2026. M02 publication on `master` was confirmed by the user with commit `416205d1591922aed7cddb0f48636a515ec7e139`; local HEAD matched and the working tree was clean before this task. Remote push success is based on the user's confirmation, not a new network query. Only M03-01 was authorized.

## Objective and approved availability convention

Prepare a small, reproducible supervised dataset for next-month meteorological SPI-3. At feature month t, inputs use observations at t or earlier; the target is the saved SPI for t+1. Training/evaluation and model selection are not part of this step.

NASA files do not establish historical publication timestamps. The user explicitly approved a **retrospective backtest with a hypothetical month-end cutoff**, while actual availability remains unknown. Consequently:

- `nominal_issue_date` is the final calendar day of t, a theoretical cutoff, not an actual historical forecast issuance.
- `actual_issue_date` stays blank. `availability_status=unknown_retrospective_assumption` and `operational_validation=false` prevent an operational interpretation.
- Calendar checks prove `feature_max_date <= nominal_issue_date < target_month`, not real-world release availability. LST calendar days are preserved; no UTC release timestamps are invented.

This is the user-approved clarification of the roadmap's emission-date criterion. The forecast-table contract requiring real availability is unchanged; these rows are a distinct retrospective supervised schema.

## Reusable transformations and features

Module: `aquamind.features.supervised`. Functions: `calendar_input`, `fit_rain_reference`, `build_supervised`, `validate_temporal_rows`, `export_unchanged`, `prepare_supervised`.

The calendar is reindexed before shifts: an absent month cannot become the previous available row. No interpolation, zero-filling, imputation, clipping or quality-based deletion is applied. Source rainfall coverage is respected. General `suspect` and review flags are deliberately not inputs or eligibility filters.

| Explicit X columns | Meaning / observation dates |
|---|---|
| `spi3_t`, `spi3_t_minus1`, `spi3_t_minus2` | Saved SPI at t, t−1, t−2 |
| `rain_mm_t`, `rain_mm_t_minus1`, `rain_mm_t_minus2` | Monthly rainfall at the same three dates |
| `rain_3m_mm_t` | Trailing rainfall sum ending at t |
| `rain_anomaly_mm_t` | Rainfall at t minus the corresponding monthly mean fitted **only on 1981–2010** |
| `target_month_sin`, `target_month_cos` | sin/cos of 2π × (target calendar month−1)/12; calendar known in advance |

Ten features, selected from the roadmap before fitting a model. Seasonal reference means have 30 valid months each in the actual input and are saved under `artifacts/reports/supervised/rain_reference.csv`. This fixed climatology is not a scaler fitted on validation/test. No ML preprocessing is learned here. Scaling, any imputation if later justified, and candidate selection belong to M03-02 on the appropriate training dates.

SPI at t−2 summarizes rainfall from t−4 through t−2, so `feature_window_start` records t−4; the latest observed feature day is the end of t. The target SPI for t+1 includes rainfall at t−1, t and t+1. Its overlap with known rainfall is expected and makes persistence an important later baseline; no rainfall observed in t+1 enters X.

Use the **explicit `FEATURES` allowlist**, never automatic selection of all numeric columns. `target_spi3`, `target_is_drought`, split/eligibility fields and all dates are outcomes/metadata, not X. The target binary indicator is nullable and uses SPI ≤−1. It is supplied for future evaluation, not as an explanatory variable.

## Actual outputs and sample sizes

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.features.supervised --retrospective
.\.venv\Scripts\python.exe -m pytest -q tests/test_supervised.py
```

No dependency added. Existing M02 files and their source/config/test fingerprints are checked against the freeze manifest; no old pipeline or M02 tests are rerun. Frozen `configs/project.toml` and calibration are not modified. New outputs resolve under its existing processed/reports directories.

| Split by target month | Target dates, inclusive | Feature-month dates | Usable / candidates |
|---|---|---|---:|
| Train | 2011-01 through 2018-12 | 2010-12 through 2018-11 | **96 / 96** |
| Validation | 2019-01 through 2021-12 | 2018-12 through 2021-11 | **36 / 36** |
| Test | 2022-01 through 2024-12 | 2021-12 through 2024-11 | **36 / 36** |
| Total | 2011–2024 | — | **168 / 168** |

Example: the January 2011 target uses December 2010 features with nominal cutoff 31 December 2010. Previous split observations may provide context for the next split; targets never cross into another split. There is no random split. Overlapping SPI windows and serial correlation mean these monthly examples are not independent seasons.

The candidate audit has 528 issue-month rows. Exactly 360 have target dates outside the configured periods (359 historical targets before 2011 plus the unavailable January 2025 target). Four historical rows have missing features because early SPI lags do not exist; February 1981 and January 2025 have missing target SPI. These reasons overlap and must not be added. **No candidate within train/validation/test is removed**, including suspect or independently unconfirmed observations.

Files:

- `data/processed/supervised_monthly.csv`: all 168 in-period rows with X, y and explicitly named metadata.
- `data/processed/supervised_train.csv`, `supervised_validation.csv`, `supervised_test.csv`: eligible rows of each split; same schema and explicit X list.
- `artifacts/reports/supervised/candidate_audit.csv`: all 528 issue-month rows with eligibility and exclusion reasons, including missing contexts and the unsupported next target.
- `artifacts/reports/supervised/summary.json`, `rain_reference.csv`, `dataset_manifest.json`: actual intervals/effectifs, reference climatology and content seal.
- `docs/m03_01_dataset_manifest.json`: versionable metadata-only copy of the seal, including source/code hashes, feature specification and exact split hashes. No observation values are embedded in it.

Version: **supervised-spi3-v1-d3f4efae90e800f3**. Main CSV SHA-256 `67b8864f03d78bf402d695c9a8a688feff8924b3bec31594ed7c24bb2b564a9a`. Test CSV SHA-256 `787e546d8e3e5a22ac752f3ed67286da69286491331a93d802ee510a89a23c9d`. Final report timestamp: `2026-12-19T19:56:00.155573+00:00`.

Exports are reused if byte-identical and refused if an existing sealed file differs. The test content and feature specification are frozen before fitting/tuning. This is a reproducibility seal, not file-access control: labels remain on disk. No model, metrics, target-based feature selection or hyperparameter tuning has occurred. Generated data remains excluded from Git.

## Essential checks actually executed

`pytest -q tests/test_supervised.py`: **5 passed in 3.91s**. Isolated SCÉNARIO FICTIF fixtures cover:

1. Exact t→t+1 alignment, target-based split boundaries and X allowlist, without source mutation.
2. Adversarial future changes: earlier X and known historical y stay unchanged; seasonal reference stays identical; changing review flags does not affect features/selection.
3. Missing calendar month and initial SPI values remain explicit; shifts do not jump the gap, missing y/X is not imputed.
4. Invalid chronology and duplicate source months are rejected.
5. Existing sealed CSV bytes are reused and a changed export is rejected without overwriting the original.

Actual export and CSV round-trip checks: **PASS**. A second export reproduced all files/seals unchanged. Additional actual-data checks passed: disjoint target sets, unique target keys, finite X/y in every usable split, nominal chronology, blank actual issuance dates, equality of local/versionable manifests and retention of the August 2023 target **+5.320032905874615**. The January 1995 extreme remains unchanged in M02; it is outside the configured ML target periods, not excluded by quality.

## Acceptance and stop point

M03-01 criteria satisfied for the **approved retrospective convention**, with unknown operational availability explicitly preserved. The M02 scientific reservations still apply, including the 119 suspect rows/35 confirmation requests; there is no automatic filtering of difficult target dates. The trained sample remains small (96 rows, 10 candidate features), and some cumulative/lag features are correlated by construction. No claim of predictive performance is made.

MVP **13/28 (46.43%)**, V1 **0/19**; M03 **NON_ATTEINT, 1/4 tasks technically complete**. Await explicit validation before **M03-02 — baselines and candidate models**. No Git mutation, commit or push was performed.
