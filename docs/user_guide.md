# User guide

Start the application from the repository root (see [README](../README.md)):

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

Choose a screen in the left panel. The **Période météo** slider applies to climate and SPI-3 only, never to dams or to the fixed 2022–2024 test.

## Reading the labels

| Label | Meaning |
|---|---|
| OBSERVATION | Published measurement (dams) |
| INDICE CALCULÉ | SPI-3 computed from gridded rainfall estimates |
| PRÉVISION RÉTROSPECTIVE | What the model would have estimated on past months |
| SCÉNARIO FICTIF | Hypotheses typed by the user |

**SPI-3** compares three months of rain with the 1981–2010 normal. Zero is normal, −1 or less is dry. It is not a dam filling rate or a measure of shortage.

## Screens

1. **Vue d'ensemble** — latest values and their dates. Weather and dams cover different periods.
2. **Sécheresse** — history, then forecast against persistence and the metrics. No alert does not mean no drought.
3. **Barrages** — select dams, filling or reserve, one day's records. 8 November 2026 is absent from the source and left empty.
4. **Qualité, carte et export** — flags, the single weather point, three CSV files with units, source and licence.
5. **Scénarios d'allocation** — set the period, supply, and for each sector the demand, the minimum to guarantee and the weight of its shortage. A higher weight is served first after all minima. If the minima cannot all be met, the scenario is declared infeasible. Export to CSV or JSON.
6. **Mailles du bassin** (V1) — SPI-3 on 9 weather cells, map by month and export. Needs the data built as described in the README.
7. **Assistant** (V1) — fixed rules, no language model; needs `requirements-agent.txt`. It cites its sources and may not understand unusual phrasing.
8. **Satellite et cultures** (V1) — two Sentinel-2 dates over one reservoir, and a crop water need computed from values you type. Water areas are estimates, never volumes.

## When something is refused

"Données indisponibles" means a prepared file is missing or differs from the validated version; the message names the file. Run `scripts/rebuild_all.py` on a fresh copy of the project, or find out why the file changed. No substitute value is shown.
