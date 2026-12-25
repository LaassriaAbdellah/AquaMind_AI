# V09-02 — Local read-only API (25/12/2026)

## Choice
- FastAPI over the prepared files and existing functions. Done before V09-01 (database): PostgreSQL is not installed and Docker was set aside by the user.
- Response schemas are not declared as Pydantic models; items reuse the dashboard export columns. The scenario input is a strict Pydantic model.

## Endpoints (/api/v1)
GET sources, zones, indicators (start, end, zone), dams (dam_id, start, end), forecasts (start, end); POST scenarios.
Errors: 404 unknown zone or dam, 422 invalid input or period, 503 prepared data absent or modified.

## Run
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-api.txt
.\.venv\Scripts\python.exe -m uvicorn aquamind.api.app:app --host 127.0.0.1 --port 8000
```

## Results
- tests/test_api.py: 11 passed. Full suite: 132 passed; ruff pass.
- Live run on 127.0.0.1: every endpoint called, 200 or the expected 404.
- The first test run printed a Windows traceback dump although all tests passed; not reproduced in 3 further runs; cause unknown.

## Limits
- No authentication or request limit (V09-04): local use only.
- Data are read once per process; restart after rebuilding.
- The /docs page loads its assets from the internet; /openapi.json works offline.
- httpx in the test client raises a deprecation warning.
