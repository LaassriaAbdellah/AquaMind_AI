"""Normalize descriptive dam observations without imputation."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tomllib

import numpy as np
import pandas as pd

from aquamind.config import PROJECT_ROOT, load_config, project_path
from aquamind.data.contracts import validate_dam_observation
from aquamind.data.prepare_raw import verify_file


NUMERIC = {"capacite_normale_Mm3": "capacity_Mm3", "reserve_Mm3": "reserve_Mm3",
           "taux_remplissage_pct": "fill_pct"}
TOLERANCE_PP = 0.01


def normalize_dams(frame: pd.DataFrame, source_names: dict[str, str],
                   source_periods: dict[str, tuple[str, str]]) -> tuple[pd.DataFrame, dict]:
    required = {"date", "barrage", "source_file", *NUMERIC}
    if not frame.columns.is_unique or not required.issubset(frame.columns) or frame.empty:
        raise ValueError("Dam input: missing/duplicate columns or empty input")
    data = frame.copy()
    dates = data["date"].astype("string").str.strip()
    parsed = pd.to_datetime(dates, format="%Y-%m-%d", errors="coerce")
    if (~dates.str.fullmatch(r"\d{4}-\d{2}-\d{2}", na=False) | parsed.isna()).any():
        raise ValueError("Dam input: invalid ISO date")
    data["date"] = parsed.dt.strftime("%Y-%m-%d")
    duplicates = int(data.duplicated().sum())
    data = data.drop_duplicates().reset_index(drop=True)
    result = pd.DataFrame({"date": data["date"], "dam_name_source": data["barrage"],
                           "source_file": data["source_file"]})
    result["dam_id"] = data["barrage"].astype("string").str.strip().map(source_names)
    if result["dam_id"].isna().any():
        raise ValueError("Dam input: unknown or missing source dam name")
    if result.duplicated(["dam_id", "date"]).any():
        raise ValueError("Dam input: conflicting duplicate dam/date")
    for source, group in result.groupby("source_file", dropna=False):
        if source not in source_periods:
            raise ValueError("Dam input: source_file absent from source registry")
        start, end = source_periods[source]
        if not group["date"].between(start, end).all():
            raise ValueError("Dam input: date outside registered source period")
    notes = pd.Series("", index=result.index, dtype="string")

    def note(mask, message):
        notes.loc[mask] = notes.loc[mask] + message + ";"

    numeric_issues = {}
    for original, target in NUMERIC.items():
        text = data[original].astype("string").str.strip()
        values = pd.to_numeric(text, errors="coerce").astype(float)
        blank = text.isna() | text.str.lower().isin(["", "na", "nan", "null", "none", "n/a"])
        sentinel = values.eq(-999)
        malformed = values.isna() & ~blank
        nonfinite = values.notna() & ~np.isfinite(values)
        result[target] = values.mask(sentinel | nonfinite)
        numeric_issues[target] = {}
        for mask, label in ((blank, "missing"), (sentinel, "sentinel"),
                            (malformed, "invalid_numeric"), (nonfinite, "nonfinite")):
            numeric_issues[target][label] = int(mask.sum())
            note(mask, f"{target}:{label}")
    capacity, reserve, fill = (result[name] for name in NUMERIC.values())
    result["fill_pct_recalculated"] = (100 * reserve / capacity.where(capacity > 0))
    result["fill_error_pp"] = (fill - result["fill_pct_recalculated"]).abs()
    changed_capacity = result.groupby("dam_id")["capacity_Mm3"].transform("nunique") > 1
    issues = {
        "capacity_nonpositive": capacity <= 0, "reserve_negative": reserve < 0,
        "reserve_above_capacity": reserve > capacity,
        "fill_outside_0_100": (fill < 0) | (fill > 100),
        "fill_inconsistent": result["fill_error_pp"] > TOLERANCE_PP + 1e-12,
        "capacity_changed": changed_capacity,
    }
    suspect = pd.Series(False, index=result.index)
    for label, mask in issues.items():
        suspect |= mask
        note(mask, label)
    missing = result[list(NUMERIC.values())].isna().any(axis=1)
    result["quality_flag"] = np.select([missing, suspect], ["missing", "suspect"], default="ok")
    result["quality_notes"] = notes
    result["source_id"] = "abh_tensift"
    result["input_file"] = "barrages_tensift_2026.csv"
    result = result.sort_values(["date", "dam_id"]).reset_index(drop=True)
    validate_dam_observation(result)
    expected = pd.date_range(result["date"].min(), result["date"].max()).strftime("%Y-%m-%d")
    coverage = {}
    for dam_id in sorted(set(source_names.values())):
        group = result[result["dam_id"] == dam_id]
        coverage[dam_id] = dict(rows=len(group), missing_dates=expected.difference(group["date"]).tolist(),
                                capacity_values_Mm3=sorted(group["capacity_Mm3"].dropna().unique().tolist()))
    report = dict(input_rows=len(frame), rows=len(result), dams=int(result["dam_id"].nunique()),
                  first_date=result["date"].min(), last_date=result["date"].max(),
                  observed_dates=int(result["date"].nunique()), calendar_days=len(expected),
                  identical_duplicates_removed=duplicates, duplicate_keys=int(result.duplicated(["dam_id", "date"]).sum()),
                  numeric_issues=numeric_issues, missing_values={name: int(result[name].isna().sum()) for name in NUMERIC.values()},
                  issue_counts={key: int(mask.sum()) for key, mask in issues.items()},
                  max_fill_error_pp=float(result["fill_error_pp"].max()) if result["fill_error_pp"].notna().any() else None,
                  quality_counts={str(k): int(v) for k, v in result["quality_flag"].value_counts().items()},
                  coverage=coverage)
    return result, report


def prepare_dams(root: Path = PROJECT_ROOT) -> dict:
    config = load_config(root)
    raw = project_path(config, "raw", root)
    inventory = json.loads((root / "docs/input_inventory.json").read_text(encoding="utf-8"))
    records = {Path(item["path"]).name: item for item in inventory["files"]}
    filename = "barrages_tensift_2026.csv"
    verify_file(raw / filename, records[filename]["bytes"], records[filename]["sha256"])
    registry = pd.read_csv(project_path(config, "source_registry", root, "outputs"), keep_default_na=False)
    source_periods, hashes = {}, {filename: records[filename]["sha256"]}
    for row in registry.to_dict("records"):
        source_name = Path(row["source_file"]).name
        if row["source_id"] == "abh_tensift" and source_name.endswith(".xlsx"):
            item = records[source_name]
            verify_file(raw / "barrages_sources" / source_name, item["bytes"], item["sha256"])
            if row["sha256"] != item["sha256"]:
                raise ValueError("Source registry hash differs from M00 inventory")
            source_periods[source_name] = row["period_start"], row["period_end"]
            hashes[source_name] = item["sha256"]
    with (root / "configs/dams.toml").open("rb") as handle:
        names = tomllib.load(handle)["source_names"]
    frame, summary = normalize_dams(pd.read_csv(raw / filename, dtype=str, keep_default_na=False), names, source_periods)
    destination = project_path(config, "dam_observation", root, "outputs")
    destination.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(destination, index=False, na_rep="")
    numeric = [*NUMERIC.values(), "fill_pct_recalculated", "fill_error_pp"]
    reread = pd.read_csv(destination, keep_default_na=False, na_values={name: [""] for name in numeric})
    validate_dam_observation(reread)
    pd.testing.assert_frame_equal(frame, reread, check_dtype=False)
    report = dict(generated_at_utc=datetime.now(timezone.utc).isoformat(), status="PASS", output=summary,
                  input_hashes=hashes, tolerance_percentage_points=TOLERANCE_PP,
                  units={"capacity_Mm3": "million m3", "reserve_Mm3": "million m3", "fill_pct": "%"},
                  xlsx_reconciliation="Source identity/hash/month checked; cell-by-cell comparison not performed; M01-01 read evidence reused",
                  output_sha256=hashlib.sha256(destination.read_bytes()).hexdigest())
    reports = project_path(config, "reports", root)
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "dam_normalization.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    result = prepare_dams()
    print(json.dumps(result["output"], ensure_ascii=False, indent=2))
    print("PASS: data/interim/dam_observation.csv; report: artifacts/reports/dam_normalization.json")
