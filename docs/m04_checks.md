# M04 — Dashboard checks and closure

Date: 22 December 2026. Scope: M04-01 to M04-04. No fitting, new forecast, imputation, dependency or Git mutation.

## Launch

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

Run from the repository root, then open http://localhost:8501. The server listens on localhost only and usage statistics are disabled (`.streamlit/config.toml`).

## Design

| File | Role |
|---|---|
| `app/streamlit_app.py` | Entry point |
| `src/aquamind/dashboard/data.py` | Verified loading, calendar gaps, CSV exports |
| `src/aquamind/dashboard/figures.py` | Pure Plotly figure functions |
| `src/aquamind/dashboard/views.py` | Four Streamlit screens |

Every table must match the SHA-256 recorded by M01, M02 or M03. An absent or modified file produces an explicit error with the recovery command and no value. Weather filters never apply to the dams or to the fixed 2022–2024 test.

| Task | Delivered |
|---|---|
| M04-01 Overview | Weather indicators, dam totals, model reliability, provenance, freshness, zone and period filters |
| M04-02 Drought | SPI-3 and rainfall history, retrospective forecast against persistence, threshold, metrics, limitations |
| M04-03 Dams | Five selectable dams, filling and reserve, daily table, 8 November 2026 left empty and labelled |
| M04-04 Quality, map, export | Quality counts, single weather point, three CSV exports |

## Decisions

- **Map:** Plotly geographic basemaps download their outlines from a CDN and tile maps need a network. A coordinate plot is used instead. It shows one point and no risk surface. The ½° × ⅝° native resolution comes from the [NASA POWER methodology page](https://power.larc.nasa.gov/docs/methodology/), read on 22 December 2026; that statement appears in its Release 9 section.
- **Dams:** shown as charts and tables only, because their coordinates are not verified.
- **Uncertainty (requirement F03):** displayed as "non estimable". No interval was validated in M03.
- **Status labels:** observation, calculated index and retrospective prediction have separate badges. Fictional scenarios belong to M05.

## Actual checks

- Full suite: **81 passed** in four parallel groups (30, 24, 20 and 7), including seven new dashboard tests.
- Dashboard tests compare displayed indicators and plotted series with the prepared CSV files. They also cover the forecast cutoff, the missing dam day, empty selection, unavailable data and exports. Four of them read local data and are skipped on a clone without it.
- `scripts/verify_project.py` and `scripts/verify_spi_release.py`: PASS.
- The four screens were rendered in headless Chrome with external hosts blocked: no external request and no JavaScript exception. The screenshots in `docs/screenshots/` come from this run and were reviewed visually.
- Defects found by that review and fixed: truncated SPI class, unreadable licence column, page icon fetched from Google, threshold label covering bars.

## Limitations

- Tested on Windows with Python 3.11.0 and Chrome, at 1400 px width. Mobile layouts were not tested.
- Verified local data is required; it is excluded from Git.
- The tables shown by Streamlit use a decimal point, while indicators use a decimal comma.
- Weather ends on 31 December 2024. Nothing displayed is a current forecast.

M04 technical GO, 4/4 tasks. User approval and manual publication are pending. M05 has not started.
