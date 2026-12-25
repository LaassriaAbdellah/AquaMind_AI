"""V07-02: daily NASA POWER series for the selected cells.

Download (network): python -m aquamind.geospatial.climate --download
Prepare (offline):  python -m aquamind.geospatial.climate
"""

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pandas as pd

from aquamind.data.weather import normalize_nasa
from aquamind.geospatial.zones import MARRAKECH, OUTPUT as ZONES, ROOT

API = "https://power.larc.nasa.gov/api/temporal/daily/point"
RAW = ROOT / "data" / "external" / "nasa_power"
PREPARED = ROOT / "data" / "processed" / "climate_grid_daily.csv"
MANIFEST = ROOT / "docs" / "v07_02_manifest.json"
START, END = "19810101", "20241231"


def request_url(lon, lat):
    return API + "?" + urlencode({
        "parameters": "T2M,PRECTOTCORR", "community": "AG", "longitude": lon,
        "latitude": lat, "start": START, "end": END, "format": "CSV",
        "time-standard": "LST"}, safe=",")


def parse_power_csv(text):
    """Return the header block and the data rows with a YYYYMMDD date column."""
    head, marker, body = text.partition("-END HEADER-")
    if not marker or "-BEGIN HEADER-" not in head:
        raise ValueError("not a NASA POWER CSV export")
    frame = pd.read_csv(io.StringIO(body.lstrip()), dtype=str)
    required = {"YEAR", "DOY", "T2M", "PRECTOTCORR"}
    if not required.issubset(frame.columns):
        raise ValueError(f"unexpected columns: {list(frame.columns)}")
    date = pd.to_datetime(frame["YEAR"] + frame["DOY"].str.zfill(3),
                          format="%Y%j").dt.strftime("%Y%m%d")
    return head, pd.DataFrame({"date": date, "T2M": frame["T2M"],
                               "PRECTOTCORR": frame["PRECTOTCORR"]})


def zones():
    return [f["properties"] for f in json.loads(ZONES.read_text(encoding="utf-8"))["features"]]


def download(pause=2.0):
    """One request per cell, never overwriting; any HTTP error stops the run."""
    RAW.mkdir(parents=True, exist_ok=True)
    for zone in zones():
        target = RAW / f"{zone['grid_id']}.csv"
        if target.exists():
            continue
        url = request_url(zone["centre_lon"], zone["centre_lat"])
        with urlopen(Request(url, headers={"User-Agent": "research-client"}), timeout=120) as reply:
            content = reply.read()
        parse_power_csv(content.decode("utf-8"))
        with target.open("xb") as handle:
            handle.write(content)
        print(f"{zone['grid_id']}: {len(content)} bytes")
        time.sleep(pause)


def prepare():
    expected = pd.date_range(START, END)
    tables, entries = [], []
    for zone in zones():
        path = RAW / f"{zone['grid_id']}.csv"
        content = path.read_bytes()
        head, frame = parse_power_csv(content.decode("utf-8"))
        table, report = normalize_nasa(frame)
        if len(table) != len(expected) or report["missing_dates"]:
            raise ValueError(f"{zone['grid_id']}: incomplete calendar")
        missing = int(table[["rain_mm", "temp_c"]].isna().sum().sum())
        quality = table["_suspect"].map({True: "suspect", False: "ok"})
        quality[table[["rain_mm", "temp_c"]].isna().any(axis=1)] = "missing"
        tables.append(table[["date", "rain_mm", "temp_c"]].assign(
            grid_id=zone["grid_id"], quality_flag=quality))
        entries.append({
            "grid_id": zone["grid_id"], "url": request_url(zone["centre_lon"], zone["centre_lat"]),
            "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest(),
            "header": [line.strip() for line in head.splitlines()[1:] if line.strip()],
            "days": len(table), "missing_values": missing,
            "suspect_rows": report["suspect_rows"],
            "mean_annual_rain_mm": round(float(table["rain_mm"].sum() / 44), 1),
            "mean_temp_c": round(float(table["temp_c"].mean()), 2)})
    merged = pd.concat(tables)[["grid_id", "date", "rain_mm", "temp_c", "quality_flag"]]
    wide = merged.pivot(index="date", columns="grid_id", values="rain_mm")
    identical = [[a, b] for i, a in enumerate(wide) for b in wide.columns[i + 1:]
                 if wide[a].equals(wide[b])]
    PREPARED.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(PREPARED, index=False, lineterminator="\n")
    return merged, {"cells": entries, "identical_rain_series": identical,
                    "rows": len(merged),
                    "prepared_sha256": hashlib.sha256(PREPARED.read_bytes()).hexdigest()}


def compare_with_mvp(merged):
    """The cell holding the MVP point should reproduce the original export."""
    grid_id = next(z["grid_id"] for z in zones() if z["contains_mvp_point"])
    old = pd.read_csv(ROOT / "inputs" / "nasa_marrakech_1981_2024.csv", dtype={"date": str})
    old, _ = normalize_nasa(old)
    new = merged[merged["grid_id"] == grid_id].set_index("date")
    old = old.set_index("date")
    return {"grid_id": grid_id, "mvp_point_lon_lat": list(MARRAKECH), "days": len(old),
            **{f"max_abs_diff_{name}": float((new[name] - old[name]).abs().max())
               for name in ("rain_mm", "temp_c")}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true", help="fetch missing cells (network)")
    if parser.parse_args().download:
        download()
    merged, report = prepare()
    report["mvp_comparison"] = compare_with_mvp(merged)
    report["generated_utc"] = datetime.now(timezone.utc).isoformat()
    MANIFEST.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for cell in report["cells"]:
        print(cell["grid_id"], cell["days"], cell["missing_values"], cell["suspect_rows"],
              cell["mean_annual_rain_mm"], cell["mean_temp_c"])
    print("identical:", report["identical_rain_series"], "mvp:", report["mvp_comparison"])


if __name__ == "__main__":
    main()
