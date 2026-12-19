# M02-04 — Essential closure checks and frozen ML handoff

18 December 2026. M02-03 was approved with the documented scientific reservations. **M02 technical decision: GO with reservations**, 4/4 tasks. User acceptance of closure and manual GitHub publication remain pending. M03 has not started.

## Commands and actual evidence

Initial freeze performed from the repository root:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/verify_spi_release.py --freeze --tests
```

Result: **PASS**, with **4 passed in 2.28s**. The three selected pytest nodes yield four cases because the analytical Gamma/zero-mass test has two parameter values. This final selection covers rolling windows with missing months/incomplete coverage, an analytical SPI calculation including zero mass, and missing outcomes/review propagation including unavailable calibration. Other M02 tests are reused from their documented results (M02-01: 10 passed; M02-02: 3 passed; M02-03: 4 passed), not added to this session's test count. No full suite, ingestion, EDA, bootstrap or installation was repeated.

Archived execution log: `artifacts/reports/spi3/release/20261218T221325728760Z.json`, with the checks, exact test selection, pytest output and return code. Frozen test evidence is also stored in `docs/m02_freeze_manifest.json`.

After freezing, verify the release without rerunning pytest:

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/verify_spi_release.py
```

This performs the release checks in memory, compares with the existing manifest and writes only a new local log and the review report. It never changes the monthly dataset, calibration or earlier evidence. `--tests` is available if later changes justify rerunning the four selected cases. `--freeze` requires `--tests` for initial evidence and refuses to overwrite a differing manifest. A failure returns a nonzero exit status and does not silently refreeze changed inputs.

The default verification was actually executed after preparing the freeze and documentation: **PASS**, log `artifacts/reports/spi3/release/20261218T221710794859Z.json`; pytest was not repeated. Publication preparation checks also passed: the 20-file candidate list exactly matches current modified/untracked files, generated-data paths stay ignored, no high-confidence secret signature was matched, and `git diff --check` found no whitespace errors in tracked modifications. These checks do not perform staging, commit or push.

## Final checks

| Check | Actual result |
|---|---|
| SPI coherence | All real three-month sums match trailing rainfall sums within 1e-10 mm; labels/threshold and calendar checked; analytical Gamma cases pass |
| Dataset reproduction | Rebuilt in memory from the saved calibration and diagnostics; exact UTF-8 CSV checksum reproduced; original CSV untouched |
| Calibration stability | Saved JSON preserved byte for byte; recomputing the fit with adversarial post-reference rain still yields exactly the saved calibration |
| Future information | Replacing rain after 2010 with 1e9 mm in an isolated in-memory SCÉNARIO FICTIF leaves the reference fit unchanged; replacing observations after December 2021 leaves all SPI through that cutoff identical to the historical-prefix calculation |
| Missing data | January/February 1981 keep null accumulation/SPI/class/drought indicator; actual finite scores have three valid input months; synthetic gap/incomplete coverage and unavailable calibration remain explicit, without imputation |
| Extremes | January 1995 −2.940830246756002 and August 2023 +5.320032905874615 unchanged; no new clipping or removal |
| Provenance | Five M02-03 input hashes and dataset checksum match; source code/configuration, tests and required local artifacts recorded in the manifest |

The adversarial rainfall values are numerical test fixtures only, never saved as climate observations. The historical reference indices use the whole 1981–2010 reference retrospectively. These checks validate the M02 calculation; they do not certify the availability of real-time inputs or the future M03 feature/split pipeline.

## Why 119 suspect rows differ from 35 confirmation requests

`suspect` is the union of two different reasons, on rows with a finite SPI:

| Disjoint group | Count | Meaning |
|---|---:|---|
| Calibration warning only | **84** | Ending month February/March: raw AD alert, no rejection after Holm; no observation-specific confirmation criterion triggered |
| Independent confirmation only | **32** | Extreme SPI, outside-reference accumulation or reviewed rainfall event; no February/March fit warning |
| Both reasons | **3** | Fit warning and observation-specific confirmation criterion |
| Total `suspect` | **119** | 84 + 32 + 3 |

Thus 87 finite scores carry the calibration warning, 35 require confirmation, with 3 in common: **87 + 35 − 3 = 119**. The intersection dates are **March 1996, March 2000 and February 2019**. There are 88 calendar rows with a calibration warning; February 1981 has undefined SPI and therefore stays `missing`, outside the 119 suspect rows.

The 35 confirmation requests are a **subset** of the 119 suspect rows. Their individual criteria overlap: 32 absolute SPI ≥2, 16 outside the same-calendar reference rainfall range, and 3 windows containing the reviewed 27 June 2023 rainfall. Do not add these criterion counts. The per-row audit `artifacts/reports/spi3/release/quality_review.csv` lists the 119 rows, each reason and its disjoint review group. The original dataset flags are unchanged.

Remaining statuses: **407 `ok`, 2 `missing`**. `ok` does not imply independent validation, `suspect` does not imply erroneous rain, and a false confirmation flag does not prove an observation correct. All values are retained. The calibration warnings concern distribution adequacy; the observation flags prioritize an independent check. Neither group is an automatic ML exclusion rule.

## Frozen release and handoff

- Release identifier: **M02-SPI3-v1**; manifest `docs/m02_freeze_manifest.json`.
- Dataset version: `drought-monthly-v1-a5a58802b94cf6d2`; **528 months / 526 finite SPI**, January 1981–December 2024; single NASA grid near Marrakech.
- CSV SHA-256: `6a5002244a660a14fb3cfe8e075d0fc46c1c75504783a9ed6cb3543879c29259`.
- Frozen calibration: `spi3-gamma-mle-v1-3b63d37eead02c1e`, **1981–2010**; JSON SHA-256 `2c31076eabca532cad28d8fa71b234255e6d02adca2fccad37a1c05d1ea0a4c2`.
- Required local files: monthly climate input, final drought CSV/sidecar, source registry, calibration, implementation trace/summary, validation summary and twelve-month diagnostic CSV. Exact paths and hashes are in the manifest. Keep these local artifacts together; their data is not embedded in Git.
- Frozen code/environment: SPI, validation and table modules; configuration loader and project TOML; requirements/lock; three M02 test files and release verifier. Source hashes normalize CRLF to LF for Windows Git compatibility; data hashes compare exact bytes. Sidecar fingerprint excludes only `generated_at_utc`, allowing an identical export's generation time to change without altering scientific content.

The release is frozen by an explicit manifest and verification failure on changes, not by OS file permissions. Rebuilding validation reports from scratch can change timestamp-containing hashes and thus the dataset version, even with equal numerical SPI; preserve the reviewed local artifacts to recover this exact release. Any intentional change requires review and a new explicit freeze/version, never silent overwriting.

The handoff preserves the planned target **SPI-3(t+1)** and target-month splits **2011–2018 / 2019–2021 / 2022–2024**. `rain_mm`, `rain_3m_mm` and `spi3` are observed quantities whose future use must respect the issue date and actual availability. Review flags, quality notes and target-derived annotations cannot become predictive features or decide which difficult target dates are excluded. No supervised table, lag features, fitted ML preprocessing, model or performance has been created in M02-04.

## Scientific limits and stop point

Gamma diagnostics and reference counts from M02-02 remain unchanged: 29/30 seasons per ending month, raw alerts February/March, no rejection after Holm. Tail adequacy is uncertain. Extreme rainfall remains unconfirmed independently; NASA overlap is the same gridded source. No extreme return period or predictive probability is certified, and SPI is not a reservoir filling measure.

No blocking defect found for the M02 handoff. **MVP 12/28 (42.86%), V1 0/19.** M02 technical GO is subject to user acceptance. Manual publication is prepared in `docs/m02_release_plan.md`; no Git mutation or push was performed. Wait for closure approval, then user confirmation of commit and push; M03-01 starts only after explicit authorization.
