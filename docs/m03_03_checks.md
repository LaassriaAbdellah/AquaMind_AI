# M03-03 — Final test evaluation and scientific limitations

19 December 2026. M03-02 approved; **M03-03 only** authorized. Ridge **α=1**, the ten sealed features, train-only StandardScaler/SVD fit and absence of train+validation refit follow the existing decision exactly. No search, calibration of probabilities, threshold tuning, clipping, quality-based removal or new dependency. M03-04 has not started.

## Protocol and one-time evaluation

`configs/evaluation.json` was created **before parsing test labels**. It fixes the three methods, drought threshold SPI ≤−1, extreme threshold |SPI|≥2, signed bias (prediction−observation), seasons and retrospective quality groups. Full-test results always use every one of the **36 target months, January 2022–December 2024**. The 96 train targets remain 2011–2018; validation is not merged into training.

Frozen selection/code/configuration/data hashes and scikit-learn **1.9.1** are checked before opening test. Only alpha=1 is fitted; the two baselines remain persistence and target-calendar-month training climatology. Test y never enters `.fit`. Quality metadata is attached **after predictions**, so no review flag enters the estimator or changes the headline sample.

Actual first command:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.models.evaluation --evaluate
```

Evaluation time: **2026-12-19T23:04:47.789428+00:00**. Predictions were archived before diagnostic analysis, with **test_evaluation_count=1**. The cache refuses changed inputs or prediction bytes and has no automatic force/re-evaluation option. Subsequent reports reuse the cache, even if `--evaluate` is supplied again.

To reproduce the report from existing predictions:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m aquamind.models.evaluation
.\.venv\Scripts\python.exe -m pytest -q tests/test_final_evaluation.py
```

Test/source/selection unchanged. Test SHA-256: `787e546d8e3e5a22ac752f3ed67286da69286491331a93d802ee510a89a23c9d`. Cached predictions SHA-256: `4bf0dea1c2c31c4cee79a4e217e40a5b446661a1fbfbe6573ca95cbe67124bf4`. Historical `docs/m03_02_selection.json` still records zero test evaluations **at selection time**; the separate M03-03 receipt records the authorized first evaluation.

## Full test: objective regression comparison

| Method | n | MAE | RMSE | Bias, predicted−observed |
|---|---:|---:|---:|---:|
| Persistence | 36 | 0.964570 | 1.345156 | −0.011231 |
| Monthly train climatology | 36 | 1.075953 | 1.460914 | +0.302288 |
| **Ridge α=1** | **36** | **0.644916** | **0.850455** | **+0.114289** |

Ridge lowers MAE by **33.14% vs persistence** on this particular test and also has lower RMSE than both baselines. Its small positive aggregate bias means slightly wetter predictions on average, but masks opposing errors in wet/dry subgroups. Persistence's nearly zero aggregate bias does not imply small errors: positive and negative errors cancel.

Ridge remains the recommendation for the subsequently authorized M03-04 **as a retrospective continuous-index estimator**, not a proven drought alarm. This recommendation confirms the validation-selected candidate; no alpha, features or threshold changed after test. The predeclared conservative baseline fallback was not triggered.

## Drought detection: substantial remaining weakness

Positive class: observed SPI ≤−1; predicted drought uses the same threshold. These are monthly classifications, not independently identified drought episodes.

| Method | TP | FN | FP | TN | Recall | Precision | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Persistence | 2 | 6 | 6 | 22 | 0.25 | 0.25 | 0.25 |
| Monthly train climatology | 0 | 8 | 0 | 28 | 0 | Undefined | 0 |
| **Ridge α=1** | **2** | **6** | **0** | **28** | **0.25** | **1.00** | **0.40** |

Ridge misses **6 of 8 dry months**, the same recall as persistence, while eliminating its six false alarms. The two detections are January/February 2024. Misses: January, March, May and December 2023; June and December 2024. Precision 100% is based on **only two predicted dry months**; it is not a reliable probability, guarantee or calibrated confidence. Climatology never predicts drought, so its precision is undefined, not fabricated as zero.

On the eight actually dry months, Ridge **MAE 0.831339**, RMSE 0.907043, bias **+0.770702**; persistence MAE 0.926449 and bias +0.557353. Ridge's typical dry-month error improves slightly, but its positive severity bias is worse. It often pulls negative SPI toward normal conditions. A continuous regression improvement therefore does not establish adequate drought sensitivity. No threshold is changed to improve these numbers.

Confusion convention: rows are observations, columns are predictions, ordered non-dry then dry, with fixed 2×2 dimensions. Zero-denominator precision/recall/F1 remain null where mathematically undefined. Primary references: [scikit-learn confusion matrix](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.confusion_matrix.html), [precision/recall/F-score definitions and undefined cases](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html). Installed runtime remains 1.9.1; online stable documentation may be newer.

## Extremes and concentration of the aggregate gain

| Target month | Observed SPI | Persistence | Ridge α=1 | Ridge error |
|---|---:|---:|---:|---:|
| July 2023 | +3.890598 | +1.839665 | +2.660397 | −1.230201 |
| August 2023 | +5.320033 | +3.890598 | +2.870976 | −2.449057 |
| January 2024 | −2.683543 | −1.957826 | −1.398029 | +1.285514 |

Only two extremely wet targets and one extremely dry target occur. On the two wet extremes, persistence MAE **1.740184** is slightly better than Ridge **1.839629**. On the single dry extreme, persistence's absolute error **0.725717** is also better than Ridge **1.285514**. The global Ridge advantage does **not** mean it wins on every extreme.

The 27 June 2023 rainfall remains an unconfirmed source observation, not an error proven by the model. June's target SPI **+1.839665** is predicted at **−0.015553** by Ridge. At the hypothetical end-May cutoff, that future rainfall is not among the observations available to the model. July/August remain influenced by the event and the unusually low summer reference, as documented in M02. The August score +5.320033 is retained, without certified tail frequency or return period.

September 2023 illustrates persistence's lag after a strong SPI change: observed **+0.068550**, persistence **+5.320033**, Ridge **+1.357652**. Its absolute errors are 5.251483 vs 1.289102. This one month contributes:

- **42.34%** of persistence's total squared test error;
- **34.43%** of the total reduction in absolute error between persistence and Ridge, computed as that month's absolute-error difference divided by the sum of differences over all 36 dates.

August alone contributes **23.04%** of Ridge's squared error. These decompositions keep all observations in the headline metrics; they reveal sensitivity to a few dates rather than deleting those dates. Even September's target is `ok`, while its **input SPI context is suspect**. Target-only quality labels do not certify the feature history.

## Influence of suspect observations: descriptive, not causal

The 119 suspect rows and 35 confirmation requests described in M02 concern the full 528-month series. In the final **36 target months**, there are **11 suspect targets**, **25 targets marked ok**, and **5 targets requesting independent confirmation**, a subset of the 11. No rows are removed. Counts below overlap where explicitly noted.

| Ridge diagnostic group | n | MAE | Bias | Share of total squared error |
|---|---:|---:|---:|---:|
| Target `ok` | 25 | 0.497780 | +0.292833 | 39.59% |
| Target `suspect` | 11 | 0.979317 | −0.291493 | **60.41%** |
| Confirmation requested | 5 | 1.624539 | −0.589252 | **54.93%** |
| June–August 2023 reviewed-event targets | 3 | 1.844826 | −1.844826 | **42.07%** |
| Any suspect SPI input month among t/t−1/t−2 | 19 | 0.820731 | −0.020710 | 76.45% |
| No such input warning | 17 | 0.448417 | +0.265171 | 23.55% |

The first two rows partition the test; the remaining groups overlap and cannot be added. The five confirmation targets have nearly equal conditional MAE for Ridge **1.624539** and persistence **1.635463**. The global gain is not evidence that uncertain observations are solved. These are associations/error contributions of frozen predictions, not an estimate of what performance would have been after correcting or excluding data. A causal influence claim would require independently verified observations and a different, separately authorized study.

## Seasonal errors and uncertainty

Each season has only nine target months (three years):

| Ridge season | n | MAE | Bias |
|---|---:|---:|---:|
| DJF | 9 | 0.604530 | +0.440009 |
| MAM | 9 | 0.447390 | +0.118115 |
| JJA | 9 | 0.867588 | −0.394762 |
| SON | 9 | 0.660158 | +0.293794 |

Summer is the weakest aggregate season here, strongly influenced by 2023; this is not a stable climatological ranking. Overlapping SPI windows, serial dependence, three test years, eight dry targets and very small extreme subgroups prevent a robust superiority/significance claim.

No calibrated forecast probabilities or validated prediction intervals are produced. Only 36 dependent validation months exist, and an interval method/coverage protocol was not validated before test. Using test residuals to manufacture calibrated intervals would be unjustified. The report provides observed error distributions, signed biases, counts and per-date contributions as uncertainty diagnostics, not nominal coverage guarantees.

Other inherited limits: one NASA grid, not a basin/national forecast; 29/30 reference seasons and uncertain Gamma tails; no independent confirmation of extreme source rainfall; hypothetical retrospective cutoffs and unknown real publication times. SPI is meteorological drought, not reservoir filling or water-shortage impact.

## Artifacts and essential checks

New module `src/aquamind/models/evaluation.py` separates frozen prediction generation, post-hoc quality joins, metrics, immutable cache and report generation. New configuration, tests and versioned `docs/m03_03_test_result.json` preserve the protocol and actual results. No change to the prior decision, feature code, training configuration, calibration or source data.

Local `artifacts/reports/final_evaluation/` contains `evaluation_receipt.json`, `test_predictions.csv` (108 rows: 3 methods × 36 dates), `test_metrics.csv`, `group_metrics.csv`, `error_ledger.csv`, `extreme_cases.csv`, `largest_ridge_errors.csv`, `summary.json` and four offline plots linked from `index.html`: timeline/residuals, observed-vs-predicted, confusion matrices, quality contributions. Confusion panels use a common color scale and explicit labels. No manual visual inspection is claimed.

`pytest -q tests/test_final_evaluation.py`: **5 passed in 4.50s**. SCÉNARIO FICTIF fixtures cover analytical bias/confusion/threshold, undefined denominators/empty groups, one-time cache/refusal of changed inputs, prediction invariance to changed test labels, and post-hoc quality annotations/error partitions without changing forecasts. No old suite, ETL, bootstrap or candidate search was rerun.

Report replay was actually executed with the fitter disabled and CSV reads restricted to the prediction cache: **PASS**, count remains one, prediction checksum unchanged. The only subsequent code change was common heatmap coloring/order, not prediction or metric logic. Final replay timestamp **2026-12-19T23:07:25.923039+00:00**. One exploratory read-only console command stalled without output and was stopped; native CSV reads replaced it, without another evaluation.

Final structural check: **PASS** for cache checksum/count, all four Plotly exports, their links in the index and the local JavaScript bundle, without loading test or refitting.

**Conclusion:** keep Ridge α=1 for the continuous retrospective SPI estimator, disclose weak drought recall and sensitivity to uncertain extremes. This is evidence for this test, not deployment readiness. M03-03 technically complete, **MVP 15/28 (53.57%), V1 0/19; M03 NON_ATTEINT, 3/4 tasks**. Wait for explicit approval before M03-04. No commit or push.
