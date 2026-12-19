# M03-02 — Simple baselines and validation-only Ridge selection

19 December 2026. M03-01 approved; **M03-02 only** authorized. M03-03 test evaluation and M03-04 inference/serialization have not started. No Git mutation or new dependency.

## Protocol fixed before the first real comparison

`configs/training.json` records the candidate families, three Ridge strengths **1, 10, 100**, deterministic SVD solver, train-only preprocessing, MAE primary/RMSE secondary, tie rules and no train+validation refit before test. The ten features and dataset content remain those sealed in M03-01.

- **Persistence:** predict SPI-3(t+1)=SPI-3(t). No fitted parameters. A strong mandatory reference because neighboring SPI-3 windows share two rainfall months.
- **Monthly training climatology:** mean training-target SPI for the target calendar month. Twelve means, **eight training targets per month**. This is the roadmap's training baseline, distinct from the 1981–2010 Gamma reference used to define SPI.
- **Ridge:** linear regression with an L2 coefficient penalty, fit on the ten predefined features. `StandardScaler` learns feature means/scales on the 96 training rows only; a pipeline applies those same statistics to validation. Target SPI remains in its original units. SVD handles the correlated/cumulatively related features deterministically. No random sampling, so seed is recorded as null rather than inventing a randomness requirement.

No Random Forest, XGBoost, polynomial expansion, automatic feature selection or large hyperparameter search: 96 training observations do not justify another family before this simple comparison. No missing X/y occurs in development splits, so no imputer is introduced. Reference calibration, anomalous values and review flags remain untouched.

Primary documentation: [Ridge objective and SVD solver](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html), [train-only preprocessing and pipelines](https://scikit-learn.org/stable/common_pitfalls.html). The installed and tested runtime is **scikit-learn 1.9.1**, unchanged from the lock; online stable documentation can describe a newer release.

## Evaluation and test isolation

Train: **96 target months, 2011–2018**. Validation: **36 target months, 2019–2021**. All five candidates predict exactly the same validation dates. No random split or folds that train on future dates. A limited fixed holdout comparison is retained rather than adding nested CV on an already small sample.

MAE = mean absolute error, in SPI units: the main measure of typical error and the sole primary selection criterion. RMSE = square root of mean squared error, also in SPI units: complementary sensitivity to larger mistakes. They are not percentages. MAPE is inappropriate around zero/negative SPI. Training metrics are descriptive resubstitution errors, not independent performance estimates.

Select the lowest validation MAE; ties within 1e-12 use lower RMSE, then simpler baseline order (persistence, climatology), then stronger Ridge regularization. This criterion was configured before real metrics were computed. If a baseline wins, it is retained. MAE and RMSE choose the same candidate here.

`read_development_split` accepts **only train or validation**, validates their hashes/chronology and never loads the global supervised table. Test bytes are hashed before/after for integrity; **test features/labels are not parsed, no prediction or metric is computed on test**. The explicit X allowlist excludes outcomes, flags and date metadata. The test seal is unchanged. None of the observations flagged in M02 is removed.

The validation block is used to select three strengths, so its winning score is optimistic as a future-performance estimate. This is a one-month retrospective holdout with the nominal month-end availability convention approved in M03-01; no real NASA release availability is established. No superiority significance, confidence interval, calibrated probability or operational forecast is claimed.

## Actual results on validation only

| Candidate | Train MAE | Validation MAE | Validation RMSE |
|---|---:|---:|---:|
| Persistence | 0.775231 | 0.979824 | 1.238291 |
| Monthly training climatology | 0.816351 | 1.021298 | 1.320394 |
| **Ridge α=1** | **0.563701** | **0.724211** | **0.947972** |
| Ridge α=10 | 0.568818 | 0.724357 | 0.951300 |
| Ridge α=100 | 0.618951 | 0.776310 | 1.037313 |

**Selected for the subsequent authorized test evaluation: Ridge α=1**, with persistence as best baseline. Validation MAE reduction vs persistence: **26.0877%**, from 0.979824 to 0.724211. This is not a test improvement or drought-detection rate.

α=1 and α=10 differ by only **0.000146 SPI MAE**. The strict predefined criterion selects α=1; that tiny gap does not establish a reliably optimal strength. No extra strengths were tried after observing the result. Train-to-validation MAE rises from 0.563701 to 0.724211: consistent with optimism and/or period differences, not proof that regularization eliminated overfitting. Only eight training years and three validation years, serial dependence and uncertain Gamma tails limit generalization.

No train+validation refit is performed. The recorded next-stage protocol is to reproduce the train-only selected fit with the same parameters and evaluate once after authorization, alongside the baselines. There is no production model pickle/inference interface at this step; M03-04 owns that delivery.

## Reproduction and files

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.models.selection
.\.venv\Scripts\python.exe -m pytest -q tests/test_model_selection.py
```

New reusable functions in `src/aquamind/models/selection.py`: persistence and monthly-climatology baselines, Ridge pipeline, regression metrics, conservative tie selection, train/validation-only reader, candidate comparison and report runner. The module refuses changed sealed development data/feature code and refuses to overwrite a differing selection decision.

Versioned `docs/m03_02_selection.json` locks protocol/code/dataset hashes, parameters, all candidate validation scores, selection and a zero test-evaluation count. No observation series are embedded. Existing M03-01 data/code/test seal remain unchanged.

Local reports under `artifacts/reports/model_selection/`:

- `candidate_metrics.csv`: five candidates, train/validation MAE/RMSE and identical sample counts.
- `validation_predictions.csv`: 180 rows, five candidates × the same 36 dates, observed/predicted SPI for validation only.
- `fit_diagnostics.json`: training monthly means, scaler means/scales/sample counts and Ridge coefficients/intercepts. Coefficients of correlated features are not causal effects or reliable standalone importance estimates.
- `validation_predictions.html` plus local Plotly JavaScript: offline chronological observed validation SPI, persistence and selected Ridge, with the −1 drought threshold as context, not a new classification evaluation.
- `summary.json`: actual run results and limitations; final run UTC **2026-12-19T22:40:05.256211+00:00**.

## Essential checks actually executed

`pytest -q tests/test_model_selection.py`: **5 passed in 8.66s**. SCÉNARIO FICTIF fixtures, never exported as observed climate:

1. Persistence identity and monthly means from training labels only.
2. Analytical MAE/RMSE and rejection of missing vectors.
3. Replacing validation X/y with huge fictitious values does not alter fitted scaler/coefficients or climatology; scaler mean equals training mean and sample count equals train length.
4. Baseline retained when better; deterministic tie preference for stronger regularization.
5. Entire runner with an intentionally invalid non-CSV test sentinel: only train/validation are parsed, test bytes unchanged, direct test loading rejected.

Actual run: **PASS**, then identical results/decision on a second deterministic execution. Checks passed for 36 matching validation dates per candidate, finite predictions, scaler fitted on 96 rows and unchanged test hash **787e546d8e3e5a22ac752f3ed67286da69286491331a93d802ee510a89a23c9d**. Offline HTML/JavaScript structure checked; no manual visual inspection claimed. No earlier test suite, bootstrap or ETL repeated.

M03-02 acceptance criteria satisfied: reproducible simple fits, train-only transforms, same-date validation comparisons, explicit selected candidate and no test-based choice. **MVP 14/28 (50%), V1 0/19; M03 NON_ATTEINT, 2/4 tasks.** Await explicit validation before M03-03. No commit or push.
