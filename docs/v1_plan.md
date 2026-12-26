# After the MVP — V1 plan and limits

V07 to V10 are built; the V11 acceptance is done (19 of 19 V1 tasks), with the limits listed in v11_checks.md. Criteria are in [ROADMAP](../ROADMAP.md).

| Order | Phase | Value | Needed before starting |
|---|---|---|---|
| 1 | V07 several grid points | Spatial validation, honest maps | Basin boundaries, climate exports, access and quotas |
| 2 | V09 API and persistence | Stable access to the same numbers | Decision that a database is worth its cost |
| 3 | V08 remote sensing and crop needs | Vegetation and water surface | Raster access, areas and crop coefficients |
| 4 | V10 assistant with cited sources | Explanations of verified numbers | LLM choice and cost approval; deterministic fallback |
| 5 | V11 acceptance | Integrated release | Phases above |

Proposed order differs from the numbering only by placing V09 before V08, which depends on external raster access. This is a proposal, not a scope change.

## MVP limits to carry forward

- Drought recall 2 of 8: any improvement needs a new protocol and an untouched test period; the 2022–2024 test is already exposed.
- Reservoir forecasting stays out of scope until multi-year stocks, inflows and releases are obtained.
- Rebuild depends on restoring three recorded timestamps. A next release should exclude generation times from fingerprints.
- Project licence not chosen; only Windows tested.
