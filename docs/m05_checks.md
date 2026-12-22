# M05 — Allocation simulator checks and closure

Date: 22 December 2026. Scope: M05-01 to M05-04. All volumes in this milestone are **SCÉNARIO FICTIF**. No observed data is read, no new dependency (SciPy was already locked), no Git mutation.

## Commands

```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/run_scenario.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_scenario_inputs.py tests/test_solver.py tests/test_scenario_app.py
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

The first command solves `configs/demo_scenario.json` (another file may be passed as argument) and writes `artifacts/reports/scenarios/<scenario_id>.json`. The screen is "Scénarios d'allocation".

## Delivered

| Task | Files | Content |
|---|---|---|
| M05-01 Inputs | `src/aquamind/scenarios/inputs.py` | Period, supply, sectors (demand, minimum, weight); readable French errors |
| M05-02 Reference and solver | `src/aquamind/scenarios/solver.py` | Proportional reference, SciPy `linprog` (HiGHS) optimum, infeasibility with reason |
| M05-03 Screen | `src/aquamind/dashboard/scenario_view.py` | Form, comparison table and chart, fictional warning |
| M05-04 Export | `src/aquamind/scenarios/export.py`, `scripts/run_scenario.py` | CSV and JSON with parameters, both results, status and units |

## Method

Minimise Σ wᵢ (Dᵢ − xᵢ) with Lᵢ ≤ xᵢ ≤ Dᵢ and Σ xᵢ ≤ S. The reference serves the minima, then shares the remainder in proportion to the remaining demands.

- **Infeasible:** Lᵢ > Dᵢ or Σ Lᵢ > S. No allocation is returned.
- **Invalid:** negative, non-finite or non-numeric values, end before start, duplicate sector. Volumes are capped at 10¹² m³ and weights at 1000.
- **Equal weights:** the linear programme has several optima. Sectors of equal weight share their total in proportion to remaining demand, so list order never decides.
- **Zero weight:** those sectors receive what the others leave.
- **Surplus:** every demand is met and the unused supply is reported.
- **Identifier:** hash of the inputs, so the same inputs give the same export.

## Actual results

Demonstration: supply 100 000 m³, demand 125 000 m³, minima 30 000 / 20 000 / 5 000 m³, weights 5 / 2 / 3 (drinking water, agriculture, industry).

| Plan | Allocations (m³) | Total deficit (m³) | Weighted deficit |
|---|---|---:|---:|
| Proportional reference | 36 429 / 52 143 / 11 429 | 25 000 | 64 286 |
| Weighted optimum | 40 000 / 45 000 / 15 000 | 25 000 | 50 000 |

The total shortage is the same in both plans. The optimum only moves it to the lowest-weighted sector, here agriculture.

- Full suite: **108 passed**, including 27 new cases. One compares 200 random fictional scenarios with a greedy solution of the same problem.
- The screen was opened in the built-in browser at about 1200 px: no console error. Truncated labels and a column hidden outside the table were found and fixed.

## Limitations

- Weights are a priority choice made by the user, not an official rule. A linear objective fills the heaviest sector first.
- One period, one supply. No losses, network, storage carry-over or water rights.
- The screen has three fixed sectors; the solver accepts any number through the JSON input.
- Weights closer than the solver tolerance (about 1e-7 relative) may be treated as equal.
- Downloads and a 1400 px or mobile layout were not checked by hand; export content is covered by tests.

M05 technical GO, 4/4 tasks. User approval and manual publication are pending. M06 has not started.
