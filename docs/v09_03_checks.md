# V09-03 — API, database and dashboard connected (25/12/2026)

## What changed
- API data source chosen by `AQUAMIND_API_SOURCE`: `files` (default) or `db`. No silent fallback: database down gives 503. Header `X-Data-Source` on each reply.
- Migration 002 stores each exact API record and its order; reload with `python -m aquamind.db.load`.
- `/api/v1/status`: source, model version, data freshness or imported row counts.
- Logs: method, path, status, duration, source. No query string, body or password; database errors log the error type only.
- Cache: verified files read once per API process; dashboard keeps API dams for 60 s.
- Dashboard: the Barrages screen reads the API when `AQUAMIND_API_URL` is a local address. Other screens read files.

## Run
```powershell
$env:AQUAMIND_API_SOURCE = "db"
.\.venv\Scripts\python.exe -m uvicorn aquamind.api.app:app --host 127.0.0.1 --port 8000
```
In a second terminal:
```powershell
$env:AQUAMIND_API_URL = "http://127.0.0.1:8000"
.\.venv\Scripts\python.exe -m streamlit run app/streamlit_app.py
```

## Results
- With the database up, database and file answers are identical on 7 requests (tests/test_api.py).
- `python -X utf8 scripts/measure_api.py` (Windows 10, Python 3.11.0, local): every call under 0.3 s, both sources; target 3 s. Process start and first dashboard load are not included.
- Dams screen through the API: no error, both sources.

## Limits
- No authentication or request limit (V09-04).
- Database tests are skipped without the database, as in CI.
- After a data rebuild, reload the database and restart the API.
