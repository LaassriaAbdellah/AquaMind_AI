# M06 — MVP acceptance report

Date: 22 December 2026. Scope: M06-01 to M06-04. No new model choice, tuning, data or dependency. No Git mutation.

## M06-01 Reproducible run

A copy of the versioned files plus `inputs/`, in an empty folder, with a new Python 3.11.0 virtual environment.

| Step | Result |
|---|---|
| `pip install -r requirements.lock`, editable install, `pip check` | PASS, 146 s (a local pip cache may have helped) |
| Pipeline with non-local connections blocked inside Python | PASS after the fix below |
| `scripts/rebuild_all.py` | 16 steps PASS, about 88 s; 110 tests passed |
| Same, without data | 104 passed, 4 skipped |
| Forecast file removed | Explicit `DataUnavailable` naming the file and the command |

**Defect found and resolved.** The first clean rebuild failed at `verify_spi`, `supervised`, `evaluation` and `model_release`. Two M02 reports and the M03 evaluation receipt embed their generation time, and recorded fingerprints cover it; the dataset version hashes one report. Table values differed only by `dataset_version`, and the rebuilt test predictions were byte-identical. `scripts/restore_release_timestamps.py` puts back the three recorded times, only when everything else matches (frozen SHA-256, or every receipt field). No frozen code, score or recorded result changed. The restored files therefore carry the original release time, not the rebuild time; rebuild times are in `artifacts/reports/rebuild/summary.json`.

Running the evaluation on a clean machine recomputes the test predictions. It is a replication of the frozen protocol, not a new evaluation: nothing may be tuned from it.

## M06-02 Scientific and publication audit

| Check | Evidence | Result |
|---|---|---|
| Splits by target date, disjoint | Rebuilt CSV: 96 / 36 / 36, 2011–2018 / 2019–2021 / 2022–2024 | PASS |
| Feature date ≤ nominal issue date < target | All three splits | PASS |
| Predictors | Ten allowlisted SPI, rain and calendar features; no review flag | PASS |
| Baselines on the same dates | Dashboard and model card | PASS |
| Uncertainty | Shown as "non estimable" | PASS |
| Real and fictional separated | Scenario screen reads no prepared table (tested) | PASS |
| Provenance and licences | Source registry, exports, README | PASS, with gaps below |
| Secrets | Pattern search of current files and history: no match | PASS |
| Data, PDF, environments never committed | History file list | PASS |
| External requests of the five screens | Headless Chrome, external hosts blocked: none; no JavaScript exception | PASS |

Gaps, not blocking: the NASA notice states no licence; Sentinel metadata redistribution is not established; the project's code has no chosen licence. Direct dependencies are BSD, MIT or Apache licensed. The pattern search is not a full security audit. No leakage test can prove real-time availability: publication dates are unknown.

## M06-03 Documentation and demonstration

README rewritten in English (former one kept as [development log](development_log.md)), [user guide](user_guide.md), [pitch](pitch.md), model card note, and five screenshots taken from the clean installation at 1400 px. QA, EDA, SPI and evaluation reports are regenerated locally by the rebuild. A clone alone is not enough: the data pack is required. No one other than the developer's agent has yet replayed the instructions, and the pitch has not been timed aloud.

## M06-04 Closure

| Definition of Done (ROADMAP §7) | Evidence |
|---|---|
| Traceable data and sources | M01, source registry |
| Reproducible EDA and SPI | M06-01 |
| Model without temporal leakage, honest baseline | M03, M06-02 |
| Runnable dashboard, five dams with true dates | M04, screenshots |
| Feasible solution or explicit infeasibility | M05 |
| Verifiable exports | M04, M05 tests |
| Runnable tests and README | M06-01 |
| No false precision, secret or imposed cost | M06-02 |

MVP technical GO, 28/28 tasks. It becomes validated when the user approves and publishes this milestone. V1 is not started: [plan](v1_plan.md).
