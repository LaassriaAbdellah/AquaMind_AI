# V07-03 — SPI-3 and model across the 9 cells (25/12/2026)

## Method
- Protocol fixed before computing: configs/v07_evaluation.json.
- Each cell has its own SPI-3 calibration on 1981–2010. Same ten features, Ridge alpha = 1, same target splits as the MVP; no tuning.
- Held-out setting: the model coefficients are learnt on the 8 other cells (training years only); the held-out cell keeps its own SPI calibration and rainfall reference.
- Run: `python -m aquamind.geospatial.spatial`. Full figures per cell: docs/v07_03_results.json.

## Result on 2022–2024 (36 months x 9 cells)

| Method | Mean MAE | MAE range | Dry cell-months detected |
|---|---:|---:|---:|
| Ridge trained on the 8 other cells | 0.625 | 0.549–0.697 | 24 / 90 |
| Ridge trained on the cell | 0.631 | 0.536–0.719 | 22 / 90 |
| Monthly climatology | 1.032 | 0.855–1.189 | 0 / 90 |
| Ridge of the MVP cell | 0.650 | 0.559–0.772 | 23 / 90 |
| Persistence | 0.872 | 0.766–0.965 | 44 / 90 |

- The MVP cell gives MAE 0.645, as in the MVP.
- Ridge has a much lower mean error than both baselines, including on held-out cells.
- **Persistence detects far more dry cell-months than any Ridge variant.** A lower mean error does not mean better drought detection; no variant is fit for warnings.

## Limits
- Not an independent test: 2022–2024 was already exposed by the MVP, and neighbouring cells are strongly related. The 90 dry cell-months are not 90 independent events.
- Weather only (rain and temperature acquired; the features use rain and season). No multimodal comparison: no other variables were acquired.
- No probability or interval. The MAE range across cells describes spread, not uncertainty.
