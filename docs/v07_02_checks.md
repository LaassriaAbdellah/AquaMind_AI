# V07-02 — Climate series for the 9 cells (25/12/2026)

## Method
- NASA POWER daily point API at each cell centre, community AG, LST, T2M and PRECTOTCORR, 1981–2024, CSV. One request per cell, no overwrite; a HTTP error stops the run.
- Raw files cached in data/external/nasa_power/ (not in Git). URL, size, SHA-256 and response header per cell: docs/v07_02_manifest.json.
- Cleaning reuses the MVP function normalize_nasa; no imputation. Output: data/processed/climate_grid_daily.csv.

## Result
- 9 cells x 16,071 days = 144,639 rows; no missing day or value, no suspect value by the screening rules.
- No two cells have identical rain series.
- The cell holding the MVP point reproduces the original Marrakech export exactly (maximum difference 0.0 for rain and temperature), which confirms the grid alignment assumed in V07-01.
- Mean annual rain per cell: 280 to 337 mm; mean temperature: 15.5 to 19.7 degC.

## Commands and results
- `python -m aquamind.geospatial.climate --download` (network), then without the flag offline.
- First run stopped on an unexpected date format (YEAR, DOY); parser fixed before any file was saved.
- `ruff check .`: pass. `pytest -q`: 116 passed.

## Limits
- Reanalysis estimates averaged per cell, not station measurements; neighbouring cells are strongly related and are not independent samples.
- A later download may differ if the provider revises data.
