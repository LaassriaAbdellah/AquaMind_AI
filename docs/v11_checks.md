# V11 — V1 acceptance (26/12/2026)

## V11-01 — End to end

| Check | Result |
|---|---|
| MVP rebuild on a clean copy (tracked files and inputs/) | 16/16 steps PASS; 181 tests passed, 6 skipped in that copy |
| Tests with the database running | 187 passed (before the fix below) |
| Database load, backup and test restore | 605 dam rows, 36 forecasts; restored tables identical |
| API from files and from the database | all requests under 0.3 s; dam screen reads it |
| Assistant evaluation | 14/15, unchanged |
| Satellite indices recomputed | same values |
| Eight screens | no exception (the one "error" box is the fictional-scenario banner) |

Not replayed: new downloads (NASA cells, Sentinel clips, basin archive), and a new local virtual environment.

## V11-02 — Audit

- **GitHub tests had failed since V09-04** (runs 5 to 7): one test needed local data. Not noticed at the V09, V10 and V08 validations. Fixed; 172 passed, 15 skipped in a copy without data. **A green run on GitHub is still to be confirmed after the push.**
- GitHub installs all optional requirements in a fresh environment: that step succeeded.
- No tracked file from inputs/ or data/, no .env; database password absent from the tree and from history; no known token pattern found.
- No paid service, no account, no language model.
- **The project has no licence.** Choosing one is the owner's decision.
- No vulnerability scan; database image and most transitive licences not reviewed.
- No expert review of the hydrology, no user test, nobody else has installed the project.
- GitHub warns that the two actions used target Node.js 20 (not blocking).

## What V1 contains

| Feature | Evidence |
|---|---|
| 9-cell drought analysis and map | v07_03_checks.md |
| Sentinel-2 indices and crop water estimate | v08_checks.md |
| Local API and PostGIS database | v09_01_checks.md, v09_02_checks.md, v09_03_checks.md, local_deployment.md |
| Rule-based assistant | v10_checks.md |

## Backlog (not built)

Dam reserve forecasting (needs years of stocks, inflows and releases), real allocation rules, detection of dry months, comparison of water areas with a reference, a language model, user accounts and internet deployment, independent evaluation.

## Demonstration (about 5 minutes)

1. Start the application (README, Quick start).
2. Vue d'ensemble, then Sécheresse: show that Ridge misses 6 dry months of 8.
3. Barrages, then Scénarios d'allocation (say SCÉNARIO FICTIF).
4. Mailles du bassin, Satellite et cultures (show the NDWI/MNDWI gap).
5. Assistant: ask a forecast, then ask it to open a gate (refused).
