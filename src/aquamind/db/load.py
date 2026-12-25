"""V09-01: apply migrations and load the verified prepared tables.

Run: python -m aquamind.db.load   (database started with compose.db.yaml)
The load only inserts or updates; it never drops tables or deletes rows.
"""

import json
import os
from pathlib import Path
import secrets

import pandas as pd
import psycopg

from aquamind.config import PROJECT_ROOT
from aquamind.dashboard import data as dashboard_data
from aquamind.dashboard import zones_view
from aquamind.serialize import CELL_COLUMNS, records

MIGRATIONS = Path(__file__).with_name("migrations")
ENV_FILE = PROJECT_ROOT / ".env"
PASSWORD_KEY = "AQUAMIND_DB_PASSWORD"


def ensure_env(path=ENV_FILE):
    """Create a local random password once; an existing file is never rewritten."""
    if not path.exists():
        path.write_text(f"{PASSWORD_KEY}={secrets.token_urlsafe(24)}\n", encoding="utf-8")
        return True
    return False


def password(path=ENV_FILE):
    if value := os.environ.get(PASSWORD_KEY):
        return value
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == PASSWORD_KEY and value.strip():
                return value.strip()
    raise RuntimeError(f"{PASSWORD_KEY} is not set; run python -m aquamind.db.load --init-env")


def connect():
    return psycopg.connect(host="127.0.0.1", port=55432, dbname="aquamind", user="aquamind",
                           password=password(), connect_timeout=5)


def migrations():
    return sorted(MIGRATIONS.glob("*.sql"))


def migrate(connection):
    """Apply each migration once, in name order."""
    applied = []
    connection.execute("CREATE TABLE IF NOT EXISTS schema_migration (name text PRIMARY KEY)")
    done = {row[0] for row in connection.execute("SELECT name FROM schema_migration")}
    for path in migrations():
        if path.name not in done:
            connection.execute(path.read_text(encoding="utf-8"))
            connection.execute("INSERT INTO schema_migration VALUES (%s)", (path.name,))
            applied.append(path.name)
    return applied


def rows(frame, columns):
    """Tuples with missing values as NULL."""
    clean = frame[columns].astype(object)
    return list(clean.where(clean.notna(), None).itertuples(index=False, name=None))


def upsert(connection, table, columns, keys, values):
    updates = ", ".join(f"{c} = EXCLUDED.{c}" for c in columns if c not in keys)
    action = f"DO UPDATE SET {updates}" if updates else "DO NOTHING"
    query = (f"INSERT INTO {table} ({', '.join(columns)}) "
             f"VALUES ({', '.join(['%s'] * len(columns))}) "
             f"ON CONFLICT ({', '.join(keys)}) {action}")
    with connection.cursor() as cursor:
        cursor.executemany(query, values)


def with_records(frame, api_frame, first=0):
    """Attach the API record of each row (same row order) and its position."""
    documents = [json.dumps(item) for item in records(api_frame)]
    return frame.assign(record=documents, ord=range(first, first + len(documents)))


def prepared():
    """Verified tables: the MVP point, the grid cells, dams, forecasts and sources."""
    bundle = dashboard_data.load_dashboard_data()
    features, _, cells, problem = zones_view.load()
    if problem:
        raise dashboard_data.DataUnavailable(problem)
    point = bundle.config["pilot"]
    point_id = bundle.drought["grid_id"].iloc[0]
    zones = [(point_id, "point", None, json.dumps(
        {"type": "Point", "coordinates": [point["longitude"], point["latitude"]]}))]
    zones += [(f["properties"]["grid_id"], "cell", f["properties"]["basin_share"],
               json.dumps(f["geometry"])) for f in features]
    point_rows = with_records(bundle.drought.assign(month=bundle.drought["month"].dt.date),
                              dashboard_data.export_drought(bundle.drought, bundle.sources))
    cell_rows = with_records(cells.assign(month=pd.to_datetime(cells["month"]).dt.date),
                             cells[CELL_COLUMNS], len(point_rows))
    drought = pd.concat([point_rows, cell_rows])
    drought = drought.rename(columns={"grid_id": "zone_id"})
    dams = with_records(bundle.dams.assign(date=bundle.dams["date"].dt.date),
                        dashboard_data.export_dams(bundle.dams, bundle.sources)).rename(
        columns={"capacity_Mm3": "capacity_mm3", "reserve_Mm3": "reserve_mm3"})
    forecast = with_records(bundle.forecast,
                            dashboard_data.export_forecast(bundle.forecast, bundle.sources))
    forecast = forecast.assign(
        target_month=bundle.forecast["target_month"].dt.date,
        nominal_issue_date=bundle.forecast["nominal_issue_date"].dt.date,
    ).rename(columns={"grid_id": "zone_id"})
    listed = bundle.sources[["source_id", "url", "license"]].drop_duplicates()
    sources = with_records(listed, listed)
    return zones, sources, drought, dams, forecast


def load(connection):
    """One transaction; returns the row count of each table."""
    zones, sources, drought, dams, forecast = prepared()
    with connection.transaction():
        with connection.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO zone (zone_id, kind, basin_share, geom) "
                "VALUES (%s, %s, %s, ST_SetSRID(ST_GeomFromGeoJSON(%s), 4326)) "
                "ON CONFLICT (zone_id) DO UPDATE SET kind = EXCLUDED.kind, "
                "basin_share = EXCLUDED.basin_share, geom = EXCLUDED.geom", zones)
        for table, frame, columns, keys in (
                ("source", sources, ["source_id", "url", "license", "ord", "record"],
                 ["source_id"]),
                ("drought_monthly", drought, ["zone_id", "month", "rain_mm", "rain_3m_mm", "spi3",
                                              "quality_flag", "calibration_id", "ord", "record"],
                 ["zone_id", "month"]),
                ("dam_observation", dams, ["dam_id", "date", "capacity_mm3", "reserve_mm3",
                                           "fill_pct", "quality_flag", "source_file", "ord",
                                           "record"],
                 ["dam_id", "date"]),
                ("forecast", forecast, ["zone_id", "target_month", "model_version",
                                        "nominal_issue_date", "spi3_pred", "observed_spi3",
                                        "kind", "ord", "record"],
                 ["zone_id", "target_month", "model_version"])):
            upsert(connection, table, columns, keys, rows(frame, columns))
    return {name: connection.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
            for name in ("zone", "source", "drought_monthly", "dam_observation", "forecast")}


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--init-env", action="store_true", help="create .env and stop")
    if parser.parse_args().init_env:
        print("created .env" if ensure_env() else ".env already exists")
        return
    with connect() as connection:
        connection.autocommit = True
        with connection.transaction():
            applied = migrate(connection)
        print("migrations applied:", applied or "none")
        print(load(connection))


if __name__ == "__main__":
    main()
