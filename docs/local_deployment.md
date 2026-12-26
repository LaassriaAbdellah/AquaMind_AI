# Local deployment (V09)

Windows with Python 3.11 and Docker Desktop. Local use only.

## Start
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-api.txt -r requirements-db.txt
.\.venv\Scripts\python.exe -m aquamind.db.load --init-env
docker compose -f compose.db.yaml up -d --wait
.\.venv\Scripts\python.exe -X utf8 -m aquamind.db.load
.\.venv\Scripts\python.exe -m uvicorn aquamind.api.app:app --host 127.0.0.1 --port 8000
```

## Environment variables
| Name | Effect | Default |
|---|---|---|
| AQUAMIND_DB_PASSWORD | Database password (also read from .env) | generated in .env |
| AQUAMIND_API_SOURCE | `files` or `db` | files |
| AQUAMIND_API_KEY | If set, /api/ requires header X-API-Key; set it for the dashboard too | not set |
| AQUAMIND_API_RATE | Requests per minute per client | 300 |
| AQUAMIND_API_URL | Dashboard reads dams from this local API | not set |

## Protections
Only the hosts 127.0.0.1 and localhost are accepted; POST bodies over 64 KiB are refused; queries bind their values.

## Backup and restore
```powershell
.\.venv\Scripts\python.exe -X utf8 scripts/db_backup.py
```
It writes data/backups/*.dump, restores it into a temporary database, compares every table and removes that temporary database. To restore for real, create a new database and run `pg_restore` into it; do not overwrite the working one before checking.

## Not suitable for exposure on a network
No HTTPS, no user accounts, a single shared key, and a rate limit held in memory.

## Direct dependency licences (installed metadata)
| Packages | Licence |
|---|---|
| fastapi, pydantic, pydantic_core, openpyxl, plotly, pytest, pyshp, ruff, annotated-doc, annotated-types, typing-inspection | MIT |
| pandas, scikit-learn, scipy, httpx, httpcore | BSD |
| numpy | BSD-3-Clause and other permissive terms |
| streamlit, opentelemetry-api | Apache-2.0 |
| psycopg, psycopg-binary | LGPL-3.0-only |
| langgraph, langchain-core (and related) | MIT |
| rasterio, affine, cligj, click-plugins | BSD |

Optional agent packages (requirements-agent.txt) declare MIT, BSD, Apache-2.0 or MPL-2.0 licences (meteorjson: MPL-2.0 and Apache-2.0 or MIT).

Transitive dependencies and the database image were not reviewed, and no vulnerability scan was run. The project itself still has no licence.
