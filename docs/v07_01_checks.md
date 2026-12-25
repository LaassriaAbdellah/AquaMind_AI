# V07-01 — Basin extent and grid cells (25/12/2026)

## Method
- Source: HydroBASINS v1c, Africa level 7, www.hydrosheds.org (Lehner and Grill, 2013). Archive 30,225,548 bytes, SHA-256 85acb0f806c3f4812c2f7aeb04e6cf77a143d0b2b214c5f4765abb2fa4781d93, kept locally under data/external/ (not in Git; HydroSHEDS License Agreement applies, redistribution restrictions).
- CRS read from the .prj file: WGS 84 geographic.
- Basin: all sub-basins sharing the MAIN_BAS of the one containing Marrakech (-8.0, 31.6): 1070029350, 9 sub-basins, 20,344 km2.
- Cells: 0.5 x 0.625 degree grid (NASA POWER meteorology, MERRA-2), kept if at least 25 % of 400 sample points fall in the basin. The threshold is a project choice.

## Result
- 9 cells in configs/grid_zones.geojson; one contains the MVP point.
- Estimated basin area inside these cells: about 19197 km2 (94 %).

## Commands and results
- `pip install -r requirements-geo.txt`, then `python -m aquamind.geospatial.zones`.
- `ruff check .`: pass. `pytest -q`: 113 passed. verify_project and verify_spi_release: pass.

## Limits
- Grid alignment is taken from the MERRA-2 description and must be checked against the data acquired in V07-02.
- The hydrological basin is not necessarily the ABH Tensift management area (coastal basins such as the one around Essaouira are separate here). To confirm with the agency.
- A cell is an average over about 3,300 km2, including mountain terrain: no local precision.
- No visual map check yet (V07-04).
