# V07-04 — Grid cell screen (25/12/2026)

- New screen « Mailles du bassin »: month selector, one flat colour per cell, dry-cell filter, table and CSV export, spatial test scores. No interpolation, no basin outline (HydroSHEDS geometry is not redistributed).
- Code: src/aquamind/dashboard/zones_view.py. The screen does not depend on the MVP tables.
- Tests: tests/test_zones_view.py (screen opens, table equals the monthly file, one shape per cell). Suite: 121 passed; ruff pass.
- Visual check in the built-in browser at 12/2024: 9 cells, legend, table and export button shown; no console error. The export download itself was not clicked.
