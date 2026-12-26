# AquaMind AI

[![tests](https://github.com/LaassriaAbdellah/AquaMind_AI/actions/workflows/tests.yml/badge.svg)](https://github.com/LaassriaAbdellah/AquaMind_AI/actions/workflows/tests.yml)

Decision-support prototype on water for the Tensift basin, Morocco. It monitors meteorological drought at one point near Marrakech, shows observed reserves of five dams, backtests a one-month drought-index forecast and compares **fictional** water-allocation scenarios. It runs locally, without network or API key. It is a research prototype, not an operating or warning system.

![Drought screen of the running application](docs/screenshots/drought.png)

## What it does

| Screen | Content | Status of the numbers |
|---|---|---|
| Vue d'ensemble | Latest climate, dam totals, model reliability, sources | Mixed, each labelled |
| Sécheresse | SPI-3 and rainfall 1981–2024, forecast backtest 2022–2024 | Calculated index, retrospective prediction |
| Barrages | Five dams, August–November 2026 | Observation |
| Qualité, carte et export | Quality flags, the single weather point, sourced CSV exports | — |
| Scénarios d'allocation | Proportional reference against weighted optimum, CSV/JSON export | **SCÉNARIO FICTIF** |
| Mailles du bassin (V1) | SPI-3 on 9 weather cells, map, export, spatial test | Calculated index, retrospective prediction |

The interface is in French. See the [user guide](docs/user_guide.md).

## How it fits together

```mermaid
flowchart LR
    W[NASA POWER daily weather] --> P[Preparation and quality checks]
    D[Dam observations] --> P
    P --> S[SPI-3 index, calibrated 1981-2010]
    S --> M[Ridge forecast and baselines]
    S --> UI[Streamlit dashboard]
    M --> UI
    P --> UI
    F[Fictional supply and demands] --> A[Allocation solver]
    A --> UI
```

## Quick start

Tested on Windows with Python 3.11.0. Other systems and versions have not been tested.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps -e .
.\.venv\Scripts\python.exe -X utf8 scripts/rebuild_all.py
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

Then open http://localhost:8501.

**Data are not in this repository.** Before `rebuild_all.py`, copy the project data pack into `inputs/`. File names, sizes and SHA-256 are listed in [the input inventory](docs/input_inventory.json), sources in [data sources](docs/data_sources.md). A new download from the providers may differ and will then be refused. Without the data, only the scenario screen and part of the tests work.

`rebuild_all.py` recreates every local table and report from `inputs/`, checks them against the recorded release and runs the tests. It took about 90 s after a 2.5 min installation on the development machine.

## Basin cells (V1, optional)

Rebuilding the 9-cell data needs a network download and is not part of `rebuild_all.py`. Put the HydroBASINS archive in `data/external/hydrobasins/` (see [data sources](docs/data_sources.md)), then:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-geo.txt
.\.venv\Scripts\python.exe -X utf8 -m aquamind.geospatial.zones
.\.venv\Scripts\python.exe -X utf8 -m aquamind.geospatial.climate --download
.\.venv\Scripts\python.exe -X utf8 -m aquamind.geospatial.spatial
```

The zones step expects the archive to be extracted in the same folder. On held-out cells Ridge has a lower mean error than persistence but detects fewer dry months ([details](docs/v07_03_checks.md)).

## Local API (V1, optional)

Read-only, no authentication, keep it on 127.0.0.1. See [endpoints and limits](docs/v09_02_checks.md).

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-api.txt
.\.venv\Scripts\python.exe -m uvicorn aquamind.api.app:app --host 127.0.0.1 --port 8000
```

## Database (V1, optional, Docker)

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-db.txt
.\.venv\Scripts\python.exe -m aquamind.db.load --init-env
docker compose -f compose.db.yaml up -d --wait
.\.venv\Scripts\python.exe -X utf8 -m aquamind.db.load
docker compose -f compose.db.yaml stop
```

Details: [V09-01](docs/v09_01_checks.md). To serve the API from the database and have the dam screen read it, see [V09-03](docs/v09_03_checks.md).

Local deployment, variables, backup and limits: [local deployment](docs/local_deployment.md).

## Assistant (V1, optional)

Fixed rules and four read-only tools, no language model: `pip install -r requirements-agent.txt`, then the Assistant screen. Results and limits: [V10](docs/v10_checks.md).

## Satellite and crop need (V1, optional)

Two Sentinel-2 dates over one reservoir and a FAO-56 calculator on typed hypotheses. Method, commands and limits: [V08](docs/v08_checks.md).

## Development

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m pytest -q
```

GitHub Actions runs these checks on Windows at each push. Data are not in the repository, so tests that need prepared tables are skipped there.

## Results

Target: SPI-3 one month ahead. Training 2011–2018 (96 months), validation 2019–2021, test 2022–2024 (36 months), split by target date.

| Method, same 36 test months | MAE | RMSE | Dry months detected |
|---|---:|---:|---:|
| Persistence (baseline) | 0.965 | 1.345 | 2 of 8 |
| Monthly climatology (baseline) | 1.076 | 1.461 | 0 of 8 |
| Ridge, alpha = 1 | **0.645** | **0.850** | **2 of 8** |

Ridge lowers the mean error by 33 % against persistence but **misses six dry months out of eight**, so it must not be used as a drought warning. See the [model card](docs/model_card.md).

## Limitations

- The MVP screens use one NASA grid point; the V1 basin screen uses 9 coarse cells, not local measurements.
- Three test years, dependent monthly windows, uncertain Gamma tails. No probability or interval is validated.
- Real publication dates of the weather data are unknown: the forecast is a retrospective backtest.
- Dam data cover four months: monitoring only, no reserve forecast.
- Allocation inputs are hypothetical; losses, network and water rights are not modelled.
- V1 limits: satellite covers one reservoir on two dates; the assistant is rule-based; the API and database are local only. See the [V1 acceptance report](docs/v11_checks.md).

## Data and licences

- Weather: NASA Langley Research Center POWER Project (citation requested; no licence stated in the supplied notice).
- Dams: Agence du Bassin Hydraulique de Tensift, ODbL 1.0.
- Sentinel-2: contains modified Copernicus Sentinel data 2026 (two local clips, not in the repository).
- HydroBASINS geometry and the WMO SPI guide stay local and are not redistributed.
- No licence has been chosen for this project's own code.

## Documentation

- [User guide](docs/user_guide.md) · [Model card](docs/model_card.md) · [Data contracts](docs/data_contracts.md) · [SPI-3 method](docs/spi3_method.md)
- [Acceptance report](docs/m06_checks.md) · [Pitch (French)](docs/pitch.md) · [Interview preparation (French)](INTERVIEW_PREPARATION.md)
- [Roadmap](ROADMAP.md) · [Progress register](PROGRESS.md) · [Development log](docs/development_log.md)

After the rebuild, interactive reports are in `artifacts/reports/`: `eda/index.html`, `spi3/validation/index.html` and `final_evaluation/index.html`.
