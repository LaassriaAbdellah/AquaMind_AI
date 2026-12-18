"""Prepare unchanged raw copies using the existing M00 input inventory."""

import calendar
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil

from openpyxl import load_workbook

from aquamind.config import PROJECT_ROOT, load_config, project_path


def verify_file(path: Path, size: int, sha256: str) -> None:
    if path.stat().st_size != size or hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        raise ValueError(f"File differs from M00 inventory: {path.name}")


def copy_verified(source: Path, destination: Path, size: int, sha256: str) -> str:
    """Copy exclusively or reuse an identical file; never overwrite a conflict."""
    verify_file(source, size, sha256)
    if destination.exists():
        verify_file(destination, size, sha256)
        return "reused"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as original, destination.open("xb") as output:
        shutil.copyfileobj(original, output)
    verify_file(destination, size, sha256)
    return "copied"


def source_metadata(item: dict) -> dict:
    """Provenance from the supplied notice, with unknown terms explicit."""
    name = Path(item["path"]).name
    start, end = item.get("first_date", ""), item.get("last_date", "")
    if name.startswith("nasa_"):
        source_id = "nasa_power_daily"
        url = "https://power.larc.nasa.gov/docs/services/api/temporal/daily/"
        license_name = "unknown; NASA POWER citation policy applies (see supplied notice)"
        zone = "grid point 31.6,-8.0; LST"
        start, end = (datetime.strptime(value, "%Y%m%d").date().isoformat() for value in (start, end))
    elif name.lower().startswith(("barrages_", "data_barrages_")):
        source_id = "abh_tensift"
        url = "https://www.data.gov.ma/data/fr/dataset/situation-journaliere-des-barrages-dans-le-bassin-du-tensift"
        license_name = "ODbL-1.0 (supplied notice); attribution ABH Tensift"
        zone = "five Tensift dams"
        if name.endswith(".xlsx"):
            month = next(number for label, number in (("aout", 8), ("sept", 9), ("oct", 10), ("nov", 11))
                         if label in name.lower())
            start = f"2026-{month:02d}-01"
            end = f"2026-{month:02d}-{calendar.monthrange(2026, month)[1]}"
    elif name.startswith("sentinel_"):
        source_id = "copernicus_stac_metadata"
        url = "https://documentation.dataspace.copernicus.eu/APIs/STAC.html"
        license_name = "unknown; no separate metadata license established in supplied notice"
        zone = "catalogue bbox -8.2,31.4,-7.8,31.8; no raster bands"
    else:
        source_id, url = "pack_documentation", "inputs/README_dataset.md"
        license_name, zone = "unknown; supplied documentation", "supplied input pack"
    return dict(source_id=source_id, url=url, license=license_name, version="unknown",
                zone=zone, period_start=start, period_end=end)


def prepare_raw(root: Path = PROJECT_ROOT) -> dict:
    config = load_config(root)
    raw = project_path(config, "raw", root)
    inventory_path = root / "docs/input_inventory.json"
    inventory_bytes = inventory_path.read_bytes()
    inventory = json.loads(inventory_bytes)
    inputs = project_path(config, "inputs", root)
    planned = []
    # Preflight every existing source/destination before any copy.
    for item in inventory["files"]:
        source = (root / item["path"]).resolve()
        if not source.is_relative_to(inputs):
            raise ValueError("Inventory source must remain inside inputs")
        destination = (raw / source.relative_to(inputs)).resolve()
        if not destination.is_relative_to(raw):
            raise ValueError("Raw destination must remain inside data/raw")
        verify_file(source, item["bytes"], item["sha256"])
        if destination.exists():
            verify_file(destination, item["bytes"], item["sha256"])
        planned.append((item, source, destination))
    generated_at = datetime.now(timezone.utc).isoformat()
    records, registry = [], []
    for item, source, destination in planned:
        action = copy_verified(source, destination, item["bytes"], item["sha256"])
        record = dict(item, raw_path=destination.relative_to(root).as_posix(), action=action)
        metadata = source_metadata(item)
        if source.suffix == ".csv":
            with destination.open(encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle)
                if reader.fieldnames != item["columns"] or next(reader, None) is None:
                    raise ValueError(f"CSV header/first record mismatch: {source.name}")
                # Counts from M00 remain applicable because the complete bytes match.
                record["row_count_basis"] = "M00 inventory, SHA-256 equality confirmed"
            if source.name.startswith("sentinel_"):
                with destination.open(encoding="utf-8-sig", newline="") as handle:
                    dates = [row["datetime"][:10] for row in csv.DictReader(handle)]
                metadata.update(period_start=min(dates), period_end=max(dates))
        elif source.suffix == ".xlsx":
            workbook = load_workbook(destination, read_only=True, data_only=True)
            try:
                record["workbook_read"] = []
                for sheet in workbook.worksheets:
                    # Bounded cell read; not a recount of formatted worksheet dimensions.
                    preview = list(sheet.iter_rows(min_row=1, max_row=5, max_col=8, values_only=True))
                    record["workbook_read"].append(dict(sheet=sheet.title, preview_rows_read=len(preview),
                                                        nonempty_preview_cells=sum(v is not None for row in preview for v in row)))
            finally:
                workbook.close()
            record["period_basis"] = "source filename/month as documented; cell-date reconciliation in M01-03"
        registry.append(dict(metadata, source_file=item["path"], access_date=inventory["audit_date"],
                             sha256=item["sha256"], transformations=
                             "Unchanged copy to " + record["raw_path"] +
                             "; access_date is M00 local inspection, upstream download date unknown"))
        records.append(record)
    registry_path = project_path(config, "source_registry", root, "outputs")
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    fields = ("source_id", "source_file", "url", "license", "version", "zone", "access_date",
              "period_start", "period_end", "sha256", "transformations")
    with registry_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(registry)
    report = dict(generated_at_utc=generated_at, inventory="docs/input_inventory.json",
                  inventory_sha256=hashlib.sha256(inventory_bytes).hexdigest(),
                  mode="verified_copy_of_supplied_extracted_files", files=records,
                  source_registry=registry_path.relative_to(root).as_posix(), status="PASS")
    (raw / "manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    result = prepare_raw()
    copied = sum(item["action"] == "copied" for item in result["files"])
    print(f"PASS: {len(result['files'])} unchanged raw inputs ({copied} copied, {len(result['files']) - copied} reused)")
    print("Manifest: data/raw/manifest.json; registry: " + result["source_registry"])
