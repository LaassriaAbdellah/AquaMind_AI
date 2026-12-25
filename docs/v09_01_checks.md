# V09-01 — PostGIS database (25/12/2026)

## Choice
- postgis/postgis:17-3.5 in Docker only (user decision), bound to 127.0.0.1:55432. Image: 218 MB download, 887 MB on disk.
- Plain SQL migration applied once, recorded in schema_migration (no migration library). psycopg without ORM.
- Password generated locally in .env (ignored by Git).

## Run
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-db.txt
.\.venv\Scripts\python.exe -m aquamind.db.load --init-env
docker compose -f compose.db.yaml up -d --wait
.\.venv\Scripts\python.exe -X utf8 -m aquamind.db.load
docker compose -f compose.db.yaml stop
```

## Results
- Loaded: 10 zones (1 point, 9 cells), 4 sources, 5,280 monthly rows, 605 dam rows, 36 forecasts.
- Second load: same counts, no migration reapplied. Data still there after a container restart.
- tests/test_db.py: constraints, spatial query, stored values equal to the prepared tables. These integration tests are skipped when the database is down (as in CI).

## Reset without destroying
`stop` keeps the data volume, and the load only inserts or updates. It does not delete rows that disappeared from the source files. Removing the volume (`down -v`) erases the database; it can be reloaded from the prepared files.

## Limits
- Local development only; backup and restore are V09-04. The dashboard and API still read files (V09-03).
