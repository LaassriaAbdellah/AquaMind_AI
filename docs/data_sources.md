# Supplied data — provenance and redistribution

Summary of the supplied `inputs/README_dataset.md` (audit dated 18 December 2026). The input files and notice remain unchanged locally. This summary records supplied provenance; no source download or remote availability check is claimed here.

| Source | Local inputs / scope | Attribution and terms recorded in the supplied notice |
|---|---|---|
| [NASA POWER](https://power.larc.nasa.gov/docs/services/api/temporal/daily/) | Two daily CSVs, 1981–2024 and 2000–2024, overlapping at latitude 31.6 / longitude -8.0, LST | NASA Langley Research Center POWER Project; [citation policy](https://power.larc.nasa.gov/). Gridded estimates, not station observations. |
| [ABH Tensift / Open Data Maroc](https://www.data.gov.ma/data/fr/dataset/situation-journaliere-des-barrages-dans-le-bassin-du-tensift) | Four source XLSX files and adapted long CSV, 605 rows, five dams, August–November 2026 | Attribution to Agence du Bassin Hydraulique de Tensift; [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) stated in notice for the dataset and adapted CSV. November 8 missing. |
| [Copernicus Data Space STAC](https://documentation.dataspace.copernicus.eu/APIs/STAC.html) | Three catalogue records for May 2024 near Marrakech | Sentinel-2 L2A metadata only; no raster bands or pixel-level quality check. No separate metadata redistribution license established by the supplied notice. |

The initial commit excludes all `inputs/`, generated `data/`, artifacts, virtual environments and reference PDFs. Dataset redistribution is not required to publish this code foundation. No license is invented for the project or supplied reference PDF. Its redistribution rights have not been established; it stays local. Source file sizes and hashes are documented in `docs/input_inventory.json`; that inventory contains metadata, not observation values.

The future acquisition/copy step M01-01 must preserve provenance and licenses and document how to obtain inputs. At M00, a clone without these local inputs cannot run their integrity check. No prepared data, fitted model, dashboard or satellite analysis is delivered yet.

## Current state (M06)

The statements above about what was not yet delivered describe M00. To rebuild, place the nine files listed in `input_inventory.json` in `inputs/` and run `scripts/rebuild_all.py`.


## HydroBASINS v1c (V07-01, 25/12/2026)

Africa level 7, www.hydrosheds.org. Lehner, B. and Grill, G. (2013), Hydrological Processes 27(15). Free for non-commercial and commercial use under the HydroSHEDS License Agreement, which restricts redistribution: the archive and basin geometry stay local.


## NASA POWER, 9 grid cells (V07-02, 25/12/2026)

Daily point API, community AG, LST; URLs and checksums in docs/v07_02_manifest.json. Attribution: NASA Langley Research Center POWER Project.


## Sentinel-2 L2A clips (V08-01, 26/12/2026)

Contains modified Copernicus Sentinel data 2026, obtained from Earth Search (Element 84) on AWS Open Data. Legal notice and checksums in docs/v08_01_manifest.json.
