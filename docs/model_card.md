# AquaMind SPI-3 model card — M03 release

## Identity and intended use

Model: `ridge_alpha_1`; version `ridge-spi3-v1-3f7de4725c538d6d`. Artifact: `configs/frozen_model.json` (portable JSON); local runtime copy: `artifacts/models/frozen_model.json`. Deterministic linear calculation with NumPy, using archived scikit-learn 1.9.1 training parameters. Target: dimensionless **SPI-3(t+1)** for one NASA grid near Marrakech (31.6 N, −8.0 E). Research/presentation use and retrospective continuous-index comparison only. No basin-wide coverage, dam-volume prediction, operational warning validation or infrastructure control.

## Data, training and selection

Gamma climatology and monthly rain-anomaly reference: **1981–2010**, frozen. Ten predictors: SPI and rain at t/t−1/t−2, trailing three-month rain at t, reference-month rain anomaly, target calendar month sine/cosine. Features must follow `features/supervised.py` and the rainfall means stored in the artifact. Source gaps remain calendar gaps, not compressed lags. No quality-based exclusion or imputation. Training: 96 target months 2011–2018. StandardScaler and Ridge fitted only to train; deterministic SVD, alpha=1, intercept. Alpha 1/10/100 compared on 36 validation months 2019–2021. Alpha=10 was nearly tied; no broad search or train+validation refit. Final test: 36 targets 2022–2024, evaluated once. M03-04 serialized existing parameters with no fit.

## Frozen test evidence

| Method | MAE | RMSE | Bias |
|---|---:|---:|---:|
| Persistence | 0.964570 | 1.345156 | −0.011231 |
| Monthly training climatology | 1.075953 | 1.460914 | +0.302288 |
| Ridge alpha=1 | 0.644916 | 0.850455 | +0.114289 |

MAE improves 33.1% over persistence; 34.4% of the total absolute-error improvement comes from September 2023 alone. Drought threshold SPI ≤−1: TP2/FN6/FP0/TN28, recall 25%, F1 0.40. Precision 100% is based on only two alerts. Dry-month bias +0.771 understates severity. August 2023 observed +5.320 → +2.871; January 2024 observed −2.684 → −1.398. Persistence beats Ridge on both extremes. No superiority significance test, calibrated probability or validated interval is claimed.

## Scientific and availability limitations

One grid, 96 training rows, correlated lag/cumulative features, overlapping SPI windows, only three test years. Uncertain Gamma tails and unconfirmed rainfall extremes affect both targets and predictors. In test, 11 suspect targets account for 60.4% of Ridge squared error; five confirmation requests, a subset, account for 54.9%. These descriptive overlapping groups do not establish causality. All scores, flags and extreme values are retained.

Actual NASA publication dates are unknown. The approved retrospective cutoff is nominal month end; no historical live issuance is asserted. Source observations end **2024-12-31**; the archived forecast table ends at target **2024-12-01**. Any UI must show both dates and historical status. Never present this as a current forecast. Missing/nonfinite features, unsupported grid or invalid dates cause explicit failure. Absence of an alert is not assurance of no drought. New geography, data, target, fit or threshold requires a separately approved protocol; the exposed test cannot be reused as a fresh tuning set.

## Reproducibility and handoff

Saved means/scales, coefficients, intercept, feature order, reference, calibration ID and fingerprints reproduce validation predictions exactly, with no fit. Forecast rows copy the immutable evaluation cache. See `m03_04_release.json` for identities, `m03_03_test_result.json` for frozen scores, and `m03_04_checks.md` for actual checks. Preserve local M02/M03 data and reports; generated observations/caches are excluded from Git under existing redistribution rules. A fresh clone includes the small parameter artifact, but reconstructing the forecast table requires those local data/cache files. Full training reproduction requires the pinned environment and original source files; it is not part of this no-refit release check.

## Note added at M06 (22 December 2026)

A full rebuild from the original input files on a clean environment now reproduces the recorded dataset, test predictions and metrics with `scripts/rebuild_all.py`; see `m06_checks.md`. It restores three recorded timestamps and changes no value. This supersedes the statement above that full training reproduction is not covered.
