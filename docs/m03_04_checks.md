# M03-04 — Frozen inference and M03 closure

Date: 19 December 2026. M03-03 approved by the user with scientific reservations. Scope: finish M03 only, with **no retraining, test optimization or new test evaluation**.

## Objectives and implementation

`aquamind.models.inference.package_model` copies the archived StandardScaler statistics and Ridge alpha=1 coefficients from M03-02. The ten features and their order are unchanged. The fit remains the original 96 training targets, January 2011–December 2018; validation remains 2019–2021 and test 2022–2024. Neither estimator construction nor `.fit` is needed. Parameters, rainfall reference means, calibration identity, training scope and source/code fingerprints are stored in small, versionable `configs/frozen_model.json`, copied to local `artifacts/models/frozen_model.json`.

The portable JSON describes the complete linear calculation:

`predicted_SPI = intercept + sum_j coefficient_j * (feature_j - training_mean_j) / training_scale_j`.

This reproduces StandardScaler followed by Ridge; it does not change the loss, penalty, coefficients or target scale. There is no pickle deserialization or additional dependency. Model version `ridge-spi3-v1-3f7de4725c538d6d` hashes canonical parameter/provenance content; `load_model` rejects a mismatching version, unexpected recipe or invalid numerical parameters. This detects accidental changes, not malicious replacement of both content and identifier.

`predict(frame, model)` selects only the fixed feature allowlist, independently of column order. It checks nonempty unique columns, a supported grid, numeric finite X, ISO dates, month starts, next-month horizon, exact nominal month-end cutoff, unique target keys and unknown actual issue date. Missing inputs cause an explicit `ValueError`; the caller should display **unavailable**, never substitute zero or a normal condition. It neither imputes nor clips. Outcome and review columns never enter X. The caller must use the frozen feature recipe and rain means to construct X; these checks cannot establish upstream measurement accuracy or actual publication availability. Load the model through `load_model` before calling `predict`.

`export_forecast` verifies the archived evaluation checksum/count and copies the selected model's 36 predictions. It does not load supervised test inputs, calculate predictions on test, refit or calculate new metrics. `forecast.csv` retains observations and retrospective quality flags for comparison, with separate names for predictions. `spi3_pred` aliases the cached `predicted_spi3`, horizon is one month. Actual `issue_date` is blank; `nominal_issue_date` is theoretical. `kind=retrospective_prediction` and `operational_validation=false` prevent confusion with live forecasts. This is the first forecast export, with an explicit contract extension documented in `data_contracts.md` and ROADMAP.

## Actual checks and results

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_inference.py
.\.venv\Scripts\python.exe -X utf8 scripts/verify_model_release.py
```

- **5 passed in 3.18 s**: JSON roundtrip and explicit feature order; missing/nonfinite/non-numeric features; chronology, horizon, grid, availability and duplicate keys; corrupted model/scale; no clipping or parameter mutation. Fixtures are explicitly fictional and separate from observed data.
- Actual packaging: the saved linear calculation matches all **36 archived validation predictions exactly** (maximum absolute difference **0.0**). This is serialization equivalence, not a new model comparison or optimization.
- Actual release verification: **PASS**, with `Ridge.fit` and `StandardScaler.fit` patched to raise, and supervised train/test/global CSV parsing forbidden. Only validation features, saved rain means, validation prediction cache and final prediction cache were read; the exported forecast was then checked against the cache.
- All 36 exported predictions and dates match the archive exactly after CSV roundtrip. Model JSON is readable from both locations and equal. Forecast SHA-256: `78adb107c174848ddd58cc3741c132ece8597a4f6516cee1d3dae7e508d34701`.
- Calibration, test CSV, frozen selection/result, evaluation receipt and cached predictions unchanged. Original test count remains **1**, cache SHA-256 `4bf0dea1c2c31c4cee79a4e217e40a5b446661a1fbfbe6573ca95cbe67124bf4`. Full evidence and code/config fingerprints: `m03_04_release.json`.
- No previous scientific suite, ETL, tuning, installation or Git mutation was repeated. M03 historical targeted tests: M03-01 **5**, M03-02 **5**, M03-03 **5**; this task adds **5**, totaling **20** across the phase. This is not a claim of a newly rerun aggregate suite.

Git has `core.autocrlf=true`. Targeted `.gitattributes` rules preserve the existing LF training/evaluation/model JSON and CRLF archived manifests/receipts, including the M02 manifest whose raw identity is referenced by M03. This prevents a checkout from silently changing byte-level protocol hashes without modifying the frozen content. Other operating systems remain untested.

Read-only publication preparation: exact list of 32 paths, `git diff --check` without whitespace errors, four expected generated/input/environment exclusions, correct targeted newline attributes and no credential-pattern matches in listed files. Git reports normal LF-to-CRLF warnings for other text documents; protected JSON endings are explicit. No staging, commit or push was performed. An initial combined shell inspection produced no output and was interrupted; the bounded checks were then completed separately, without fitting or evaluation.

## Freshness, limitations and closure

Last source observation: **2024-12-31**; last archived prediction target: **2024-12-01**, based on November features. The model exports historical backtest predictions, not a current prediction for December 2026. No January 2025 outcome or live feed is invented. Actual NASA publication dates are unknown; month-end availability is the approved retrospective assumption. Gamma calibration stays **1981–2010** and all extremes/review flags remain unchanged.

Ridge test MAE **0.644916**, RMSE **0.850455**, bias **+0.114289**, vs persistence **0.964570 / 1.345156** and monthly train climatology **1.075953 / 1.460914**. These are the frozen M03-03 results. Drought recall **2/8 (25%)**, six misses, dry-month bias **+0.770702**; no validated probabilities or prediction intervals. The 36 test months are dependent and cover only three years and one NASA grid. Extreme tail uncertainty and independent-confirmation requests remain material; a continuous-error improvement is not an operational drought-alert validation.

**M03 technical GO, 4/4 tasks**, with reservations in the [model card](model_card.md). User approval of milestone closure/publication remains pending. AGENTS now defaults to autonomous tasks within an authorized milestone, full task/interview documentation and a manual approval/commit/push stop at each milestone. M04 has not started and requires explicit authorization.
