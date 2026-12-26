# V09-04 — Hardening and documentation (26/12/2026)

- API: optional key, rate limit, body size limit, trusted hosts; tests/test_security.py.
- scripts/db_backup.py run on the local database: all six tables identical after restore (10 zones, 4 sources, 5,280 monthly rows, 605 dam rows, 36 forecasts, 2 migrations).
- With the database up: 152 tests passed. Dashboard read the dams through a key-protected API, both sources.
- Deployment, variables, limits and licences: docs/local_deployment.md.
- Not done: vulnerability scan, review of transitive licences, any network deployment.
