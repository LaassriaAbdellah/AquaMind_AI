# MVP data contracts — version 1

These are planned prepared outputs, not datasets already generated. CSV UTF-8 is the default local exchange format. No database or schema library is required. Column names below are the English names retained from the roadmap; no existing prepared output requires migration. Additional columns must be documented before use.

## Shared conventions

- Dates: ISO `YYYY-MM-DD`, without timezone for calendar days. NASA dates describe LST days; do not silently relabel them as UTC. Monthly `month` and `target_month` use the first day of the represented month. Split bounds are inclusive and refer to target months.
- Real numeric values, never numeric strings or booleans. Missing numeric values remain null (blank in CSV), not zero, `-999` or an invented observation. Preserve original files and values; conversions and anomalies belong in the QA report.
- `quality_flag`: `ok`, `missing`, `suspect`. A row with missing required measurements is `missing`; otherwise a suspicious value is `suspect`. `ok` only means that implemented checks passed. Absence of a row is reported separately in coverage; it must never silently imply a zero measurement.
- `grid_id`: `marrakech_31.6_-8.0`, one representative NASA grid point. `dam_id`: stable explicit source-name mapping established in M01-03; do not infer verified coordinates from names. Keep source labels as `dam_name_source` in dam outputs.
- `source_id`: stable product identifier, initially `nasa_power_daily` or `abh_tensift`; source registry key adds `source_file` to distinguish files. Relative source paths and hashes link records to unchanged inputs.
- `calibration_id` and `model_version`: identifiers linked to the future saved parameters/configuration and artifacts, never an invented trained-model version.

## Tables and keys

`str` = nonempty text, `float?` = nullable real number. All other fields below are required and non-null unless indicated.

| Table / configured output | Unique key | Required columns and meaning |
|---|---|---|
| `climate_daily` / `data/interim/climate_daily.csv` | `grid_id,date` | `grid_id:str`, `date:ISO day`, `rain_mm:float?` (daily precipitation depth, mm), `temp_c:float?` (daily mean °C), `source_id:str`, `quality_flag:str` |
| `dam_observation` / `data/interim/dam_observation.csv` | `dam_id,date` | `dam_id:str`, `dam_name_source:str`, `date:ISO day`, `capacity_Mm3:float?`, `reserve_Mm3:float?`, `fill_pct:float?`, `source_file:str`, `quality_flag:str` |
| `drought_monthly` / `data/processed/drought_monthly.csv` | `grid_id,month` | `grid_id:str`, `month:ISO month start`, `rain_mm:float?` (monthly total), `rain_3m_mm:float?`, `spi3:float?` (dimensionless), `quality_flag:str`, `calibration_id:str` |
| `forecast` / `data/processed/forecast.csv` | `grid_id,issue_date,target_month,model_version` | `grid_id:str`, `issue_date:ISO day`, `target_month:ISO month start`, `horizon_months:int` (=1), `spi3_pred:float`, `model_version:str`, `kind:str` (=prediction) |
| `scenario` / `artifacts/reports/scenarios/<scenario_id>.json` | `scenario_id` | `scenario_id:str`, `period_start:ISO day`, `period_end:ISO day`, `supply_m3:float`, `sectors:list` (below), `status:str` (feasible/infeasible), `kind:str` (=simulation), `label:str` (=SCÉNARIO FICTIF) |
| `source_registry` / `data/interim/source_registry.csv` | `source_id,source_file` | `source_id:str`, `source_file:str`, `url:str`, `license:str`, `version:str`, `zone:str`, `access_date:ISO day or null`, `period_start:ISO day or null`, `period_end:ISO day or null`, `sha256:str` (64 hex), `transformations:str` |

Source registry dates and versions must come from evidence. Use an explicit `unknown` value for unavailable license/version metadata, with a redistribution restriction until reviewed; never infer an official collection date from a filesystem modification time. `access_date` records the documented local receipt/inspection date with that event explained in `transformations` if upstream download timing is unknown. Sentinel metadata retains its own catalogue schema and is not a raster observation table.

Optional climate variables, only if available: `temp_min_c`, `temp_max_c`, `rh_pct`, `wind_ms`, `solar_mj_m2_day`; their absence does not justify interpolation. The two NASA files overlap and must be checked before combination. The first validator currently checks only the required core columns.

Scenario sectors contain `sector_id:str`, `demand_m3:float`, `minimum_m3:float`, `weight:float`, and nullable `allocation_m3` / `deficit_m3`. Weights are dimensionless; volumes refer to the same period as supply. An infeasible scenario has null results and an explicit reason. Solver comparisons, totals, full parameter validation and CSV flattening will be specified and tested in M05. This is a storage convention, not an implemented optimizer.

## Scientific and availability rules

The configured reference is January 1981–December 2010. SPI uses rolling three-month rain and a separate calendar-month fit; incomplete months propagate missingness. No future observations enter calibration or features. `quality_flag=missing` covers undefined SPI at the start or incomplete input; calibration diagnostics will distinguish instability in M02.

Training target months: 2011–2018; validation: 2019–2021; test: 2022–2024. At emission, features must be available and dated no later than `issue_date`; the target month must follow the emission month by one month. An issue date records actual data availability, not an assumed real-time feed. Uncertainty fields are added only after validation; no probability or interval is fabricated.

Dam data remains descriptive August–November 2026 with November 8 absent. Mm³ is one million m³, and filling is a percent, not SPI. Weather 1981–2024 and dams 2026 cannot be joined as contemporaneous observations.

## Implementation boundary

`aquamind.config.load_config` validates the local configuration without reading datasets or creating directories. `project_path` resolves configured paths from the repository root, including explicit roots for tests. The default root supports this repository's editable installation; a standalone wheel without the repository configuration is not a supported deployment yet.

`aquamind.data.contracts.validate_climate_daily` is the first executable contract: required columns, ISO calendar dates, unique grid/date keys, text IDs, real numeric dtypes, finite non-null values and required quality flags. It neither converts source data nor fills missing values nor changes the frame. It allows flagged source anomalies for later QA. It does not check completeness, provenance against the registry, geography against config or optional variables; these belong to M01. The other table schemas above are documented contracts; their runtime validators and scientific checks arrive with the corresponding steps.
