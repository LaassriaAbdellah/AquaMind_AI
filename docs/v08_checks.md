# V08 — Remote sensing and crop need (26/12/2026)

## V08-01 — Rasters
- Sentinel-2 L2A from the public Earth Search catalogue (AWS Open Data), no account: 18/08/2026 and 16/11/2026, bands B03, B04, B08, B11 and SCL, window bbox [-8.20, 31.27, -8.08, 31.40] around the Lalla Takerkoust reservoir (17 MB of clips, not in Git).
- A first smaller window cut the reservoir; it was enlarged and fetched again.
- docs/v08_01_manifest.json: URLs, checksums, processing baseline, offset flag, attribution.
- The distributor had already removed the processing offset; reflectance = value x 0.0001 (checked: minimum values near zero).
- WaPOR ET0 was not tried.

## V08-02 — Indices and water (docs/v08_02_results.json)
| Date | Valid | Largest water body NDWI / MNDWI (km2) | NDVI > 0.4 | Observed reserve (Mm3) |
|---|---:|---:|---:|---:|
| 18/08/2026 | 100 % | 3.86 / 2.08 | 4.1 % | 38.276 |
| 16/11/2026 | 100 % | 4.26 / 4.23 | 10.3 % | 40.753 |

- Both indices show more water in November, as the observed reserve does. Two dates do not validate a relation and no area is turned into a volume.
- **The two indices disagree strongly in August** (cause not established): the August area is uncertain.
- No comparison with the JRC water history, no calibrated threshold, no field check. Vegetation change is not attributed to any cause.

## V08-03 — Crop need
ETc = Kc x ET0; net = max(0, ETc - effective rain); gross m3 = net x ha x 10 / efficiency. All inputs are typed by the user; nothing is taken from the images.

## V08-04 — Screen « Satellite et cultures »
Two dates side by side, three layers, quality share, warnings, CSV and JSON export. Checked visually in the built-in browser (colour layer and figures; no console error). The crop form is covered by tests, not by the visual check.

## Commands
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-imagery.txt
.\.venv\Scripts\python.exe -X utf8 -m aquamind.geospatial.imagery
.\.venv\Scripts\python.exe -X utf8 -m aquamind.geospatial.indices
```
