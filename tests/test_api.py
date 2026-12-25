"""V09-02 contract and error tests; scenario values are fictional."""

import json

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from aquamind.api import app as api  # noqa: E402
from aquamind.config import PROJECT_ROOT  # noqa: E402
from aquamind.dashboard import data  # noqa: E402
from aquamind.scenarios.export import to_payload  # noqa: E402
from aquamind.scenarios.inputs import scenario_from_dict  # noqa: E402
from aquamind.scenarios.solver import solve  # noqa: E402

DEMO = json.loads((PROJECT_ROOT / "configs/demo_scenario.json").read_text(encoding="utf-8"))
client = TestClient(api.app)


@pytest.fixture
def tables():
    try:
        return api.bundle()
    except data.DataUnavailable as error:
        pytest.skip(str(error))


def test_openapi_lists_the_endpoints():
    paths = client.get("/openapi.json").json()["paths"]
    for name in ("sources", "zones", "indicators", "dams", "forecasts", "scenarios"):
        assert f"/api/v1/{name}" in paths


def test_scenario_equals_the_solver():
    reply = client.post("/api/v1/scenarios", json=DEMO)
    assert reply.status_code == 200
    assert reply.json() == json.loads(json.dumps(to_payload(solve(scenario_from_dict(DEMO)))))


@pytest.mark.parametrize("body", [
    {**DEMO, "supply_m3": -1}, {**DEMO, "extra": 1}, {**DEMO, "supply_m3": "100"}, {}])
def test_bad_scenario_is_refused(body):
    assert client.post("/api/v1/scenarios", json=body).status_code == 422


def test_non_finite_number_is_refused():
    body = json.dumps({**DEMO, "supply_m3": float("nan")})
    reply = client.post("/api/v1/scenarios", content=body,
                        headers={"content-type": "application/json"})
    assert reply.status_code == 422


def test_unavailable_data_gives_503():
    def broken():
        raise data.DataUnavailable("fictional")

    api.app.dependency_overrides[api.tables] = broken
    try:
        assert client.get("/api/v1/dams").status_code == 503
    finally:
        api.app.dependency_overrides.clear()


def test_zones_come_from_the_versioned_file():
    assert len(client.get("/api/v1/zones").json()["items"]) == 9


def test_values_equal_dashboard_exports(tables):
    for path, expected in (
            ("dams", data.export_dams(tables.dams, tables.sources)),
            ("forecasts", data.export_forecast(tables.forecast, tables.sources)),
            ("indicators", data.export_drought(tables.drought, tables.sources))):
        assert client.get(f"/api/v1/{path}").json()["items"] == api.records(expected)


def test_filters_and_unknown_identifiers(tables):
    items = client.get("/api/v1/indicators?start=2024-01-01&end=2024-03-01").json()["items"]
    assert [i["month"] for i in items] == ["2024-01-01", "2024-02-01", "2024-03-01"]
    assert client.get("/api/v1/dams?dam_id=nope").status_code == 404
    assert client.get("/api/v1/indicators?zone=nope").status_code == 404
    assert client.get("/api/v1/dams?start=2026-09-01&end=2026-08-01").status_code == 422


def test_status_reports_model_and_state():
    body = client.get("/api/v1/status").json()
    assert body["data_source"] == "files" and body["model_version"].startswith("ridge-")
    assert body["state"] in ("ok", "unavailable")


def test_log_holds_no_query_or_secret(caplog, monkeypatch):
    monkeypatch.setenv("AQUAMIND_DB_PASSWORD", "fictional-secret-value")
    with caplog.at_level("INFO", logger="aquamind.api"):
        client.get("/api/v1/zones?token=fictional-query-value")
    assert "/api/v1/zones" in caplog.text
    assert "fictional-secret-value" not in caplog.text
    assert "fictional-query-value" not in caplog.text


def test_point_identifier_matches_the_data(tables):
    assert set(tables.drought["grid_id"]) == {api.data_point_id()}


def test_database_answers_like_the_files(tables, monkeypatch):
    pytest.importorskip("psycopg")
    paths = ["sources", "dams", "forecasts", "indicators",
             "indicators?zone=cell_31.50N_8.125W", "dams?start=2026-11-01&end=2026-11-07",
             "indicators?start=2024-01-01"]
    from_files = [client.get(f"/api/v1/{p}").json() for p in paths]
    monkeypatch.setenv("AQUAMIND_API_SOURCE", "db")
    if client.get("/api/v1/status").json()["state"] != "ok":
        pytest.skip("database not available")
    for path, expected in zip(paths, from_files):
        assert client.get(f"/api/v1/{path}").json() == expected, path
    assert client.get("/api/v1/dams?dam_id=nope").status_code == 404
