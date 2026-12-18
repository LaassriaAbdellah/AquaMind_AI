"""Deterministic daily NASA POWER normalization; no statistical imputation."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from aquamind.config import PROJECT_ROOT, load_config, project_path
from aquamind.data.contracts import validate_climate_daily
from aquamind.data.prepare_raw import verify_file


VARIABLES = {
    "PRECTOTCORR": "rain_mm", "T2M": "temp_c", "T2M_MIN": "temp_min_c",
    "T2M_MAX": "temp_max_c", "RH2M": "rh_pct", "WS2M": "wind_ms",
    "ALLSKY_SFC_SW_DWN": "solar_mj_m2_day",
}
CORE = ["rain_mm", "temp_c"]
OPTIONAL = [value for value in VARIABLES.values() if value not in CORE]
LONG_FILE = "nasa_marrakech_1981_2024.csv"
SHORT_FILE = "nasa_marrakech_2000_2024.csv"
UNITS = {"rain_mm": "mm per LST day", "temp_c": "degC", "temp_min_c": "degC",
         "temp_max_c": "degC", "rh_pct": "%", "wind_ms": "m/s",
         "solar_mj_m2_day": "MJ/m2 per LST day"}


def normalize_nasa(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Normalize one source; reject invalid dates/conflicting duplicate days."""
    required = {"date", "T2M", "PRECTOTCORR"}
    if not frame.columns.is_unique or not required.issubset(frame.columns):
        raise ValueError("NASA input requires unique columns date, T2M, PRECTOTCORR")
    text_dates = frame["date"].astype("string").str.strip()
    dates = pd.to_datetime(text_dates, format="%Y%m%d", errors="coerce")
    invalid = ~text_dates.str.fullmatch(r"\d{8}", na=False) | dates.isna()
    if invalid.any():
        raise ValueError(f"NASA input contains {int(invalid.sum())} invalid YYYYMMDD dates")
    # Only byte/value-identical source records can be deduplicated safely.
    unique = frame.copy()
    unique["date"] = dates.dt.strftime("%Y-%m-%d")
    identical_duplicates = int(unique.duplicated().sum())
    unique = unique.drop_duplicates()
    if unique["date"].duplicated().any():
        raise ValueError("NASA input contains conflicting duplicate dates; source review required")
    result = pd.DataFrame(index=unique.index)
    result["date"] = unique["date"]
    notes = pd.Series("", index=unique.index, dtype="string")
    counts = {}

    def note(mask: pd.Series, label: str) -> None:
        notes.loc[mask] = notes.loc[mask] + label + ";"

    for original, name in VARIABLES.items():
        if original not in unique:
            continue
        text = unique[original].astype("string").str.strip()
        numeric = pd.to_numeric(text, errors="coerce").astype(float)
        blank = text.isna() | text.str.lower().isin(["", "na", "nan", "null", "none", "n/a"])
        sentinel = numeric.eq(-999)
        malformed = numeric.isna() & ~blank
        infinite = numeric.notna() & ~np.isfinite(numeric)
        numeric = numeric.mask(sentinel | infinite)
        result[name] = numeric
        for mask, label in ((blank, "missing"), (sentinel, "sentinel"),
                            (malformed, "invalid_numeric"), (infinite, "nonfinite")):
            note(mask, f"{name}:{label}")
        counts[name] = {"blank": int(blank.sum()), "sentinel": int(sentinel.sum()),
                        "invalid_numeric": int(malformed.sum()), "nonfinite": int(infinite.sum())}
    suspect = pd.Series(False, index=unique.index)
    for name in result.columns.intersection(["rain_mm", "wind_ms", "solar_mj_m2_day"]):
        mask = result[name] < 0
        suspect |= mask
        note(mask, f"{name}:negative")
    if "rh_pct" in result:
        mask = (result["rh_pct"] < 0) | (result["rh_pct"] > 100)
        suspect |= mask
        note(mask, "rh_pct:outside_0_100")
    # Broad screening bounds, not a local climatological outlier model.
    for name in result.columns.intersection(["temp_c", "temp_min_c", "temp_max_c"]):
        mask = (result[name] < -90) | (result[name] > 60)
        suspect |= mask
        note(mask, f"{name}:outside_screening_bounds")
    if {"temp_min_c", "temp_max_c"}.issubset(result.columns):
        mask = ((result["temp_min_c"] > result["temp_max_c"]) |
                (result["temp_c"] < result["temp_min_c"]) |
                (result["temp_c"] > result["temp_max_c"]))
        suspect |= mask
        note(mask, "temperature_order")
    result["_suspect"] = suspect
    result["_notes"] = notes
    result = result.sort_values("date").reset_index(drop=True)
    gaps = pd.date_range(result["date"].min(), result["date"].max()).difference(pd.to_datetime(result["date"])) if len(result) else []
    report = dict(input_rows=len(frame), unique_rows=len(result), identical_duplicates_removed=identical_duplicates,
                  missing_dates=[str(day.date()) for day in gaps], value_issues=counts,
                  suspect_rows=int(suspect.sum()))
    return result, report


def combine_nasa(long: pd.DataFrame, short: pd.DataFrame, grid_id: str) -> tuple[pd.DataFrame, dict]:
    """Use long source for core values; attach short-source optional variables."""
    long = long.set_index("date")
    short = short.set_index("date")
    overlap = long.index.intersection(short.index).sort_values()
    comparison = {}
    conflict_dates = set()
    for name in CORE:
        left, right = long.loc[overlap, name], short.loc[overlap, name]
        comparable = left.notna() & right.notna()
        diff = (left - right).abs()
        differs = comparable & (diff > 1e-8)
        missing_disagreement = left.isna() ^ right.isna()
        conflict_dates.update(overlap[differs | missing_disagreement])
        comparison[name] = dict(compared=int(comparable.sum()), differing_values=int(differs.sum()),
                                missing_disagreements=int(missing_disagreement.sum()),
                                max_absolute_difference=float(diff[comparable].max()) if comparable.any() else None,
                                differing_dates=overlap[differs | missing_disagreement].tolist())
    all_dates = long.index.union(short.index).sort_values()
    if not len(all_dates):
        raise ValueError("NASA sources are empty")
    calendar = pd.date_range(all_dates.min(), all_dates.max()).strftime("%Y-%m-%d")
    output = pd.DataFrame(index=calendar)
    for name in CORE:
        # Missing long values remain missing; fallback only for days absent entirely.
        output[name] = long[name].reindex(calendar).where(calendar.isin(long.index), short[name].reindex(calendar))
    for name in OPTIONAL:
        output[name] = short[name].reindex(calendar) if name in short else np.nan
    present_long, present_short = calendar.isin(long.index), calendar.isin(short.index)
    expected_short = ((calendar >= short.index.min()) & (calendar <= short.index.max())) if len(short) else np.zeros(len(calendar), dtype=bool)
    output["source_file"] = np.where(present_long, LONG_FILE, np.where(present_short, SHORT_FILE, ""))
    output["extra_source_file"] = np.where(present_short, SHORT_FILE, "")
    output["quality_notes"] = (long["_notes"].reindex(calendar).fillna("") + short["_notes"].reindex(calendar).fillna(""))
    conflict = output.index.isin(conflict_dates)
    output.loc[conflict, "quality_notes"] += "overlap_conflict:long_source_retained;"
    absent = ~present_long & ~present_short
    output.loc[absent, "quality_notes"] += "missing_source_day;"
    output.loc[expected_short & ~present_short, "quality_notes"] += "optional_source_day_missing;"
    suspect = long["_suspect"].reindex(calendar).fillna(False) | short["_suspect"].reindex(calendar).fillna(False) | conflict
    missing = output[CORE].isna().any(axis=1) | (expected_short & output[OPTIONAL].isna().any(axis=1))
    output["quality_flag"] = np.select([missing, suspect], ["missing", "suspect"], default="ok")
    output["optional_data_status"] = np.where(expected_short, np.where(output[OPTIONAL].isna().any(axis=1), "missing", "available"), "not_provided")
    output["grid_id"] = grid_id
    output["source_id"] = "nasa_power_daily"
    output.index.name = "date"
    output = output.reset_index()
    validate_climate_daily(output)
    report = dict(overlap_days=len(overlap), overlap_start=overlap.min() if len(overlap) else None,
                  overlap_end=overlap.max() if len(overlap) else None, comparison=comparison,
                  added_missing_days=int(absent.sum()), rows=len(output), first_date=output["date"].min(),
                  last_date=output["date"].max(), duplicate_grid_dates=int(output.duplicated(["grid_id", "date"]).sum()),
                  quality_counts={str(k): int(v) for k, v in output["quality_flag"].value_counts().items()},
                  missing_values={name: int(output[name].isna().sum()) for name in CORE + OPTIONAL},
                  value_ranges={name: {"min": float(output[name].min()) if output[name].notna().any() else None,
                                       "max": float(output[name].max()) if output[name].notna().any() else None}
                                for name in CORE + OPTIONAL},
                  optional_status_counts={str(k): int(v) for k, v in output["optional_data_status"].value_counts().items()})
    return output, report


def prepare_weather(root: Path = PROJECT_ROOT) -> dict:
    config = load_config(root)
    inventory = json.loads((root / "docs/input_inventory.json").read_text(encoding="utf-8"))
    normalized, sources = [], {}
    for filename in (LONG_FILE, SHORT_FILE):
        item = next(f for f in inventory["files"] if f["path"] == "inputs/" + filename)
        path = project_path(config, "raw", root) / filename
        verify_file(path, item["bytes"], item["sha256"])
        frame, summary = normalize_nasa(pd.read_csv(path, dtype=str, keep_default_na=False))
        sources[filename] = dict(summary, sha256=item["sha256"])
        normalized.append(frame)
    output, summary = combine_nasa(*normalized, config["pilot"]["grid_id"])
    destination = project_path(config, "climate_daily", root, "outputs")
    destination.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(destination, index=False, na_rep="")
    # Verify the actual CSV handed to downstream modules, not just the in-memory frame.
    reread = pd.read_csv(destination, dtype={"date": str}, keep_default_na=False, na_values={name: [""] for name in CORE + OPTIONAL})
    validate_climate_daily(reread)
    pd.testing.assert_frame_equal(output, reread, check_dtype=False, check_index_type=False)
    report = dict(generated_at_utc=datetime.now(timezone.utc).isoformat(), sources=sources, output=summary,
                  units=UNITS, time_standard="LST", overlap_policy="long core retained; no imputation; conflicts flagged",
                  output_file=destination.relative_to(root).as_posix(), output_sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                  status="PASS")
    reports = project_path(config, "reports", root)
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "weather_normalization.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    report = prepare_weather()
    print(json.dumps(report["output"], ensure_ascii=False, indent=2))
    print("PASS: " + report["output_file"] + "; report: artifacts/reports/weather_normalization.json")
