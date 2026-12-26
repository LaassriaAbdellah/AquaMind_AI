"""V09-04 basic security checks; keys are fictional."""

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from aquamind.api import app as api  # noqa: E402
from aquamind.api import security  # noqa: E402

client = TestClient(api.app)


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    monkeypatch.delenv(security.KEY_VARIABLE, raising=False)
    monkeypatch.delenv(security.RATE_VARIABLE, raising=False)
    security.limiter.reset()
    yield
    security.limiter.reset()


def test_key_is_required_only_when_set(monkeypatch):
    assert client.get("/api/v1/zones").status_code == 200
    monkeypatch.setenv(security.KEY_VARIABLE, "fictional-key")
    assert client.get("/api/v1/zones").status_code == 401
    assert client.get("/api/v1/zones", headers={"X-API-Key": "wrong"}).status_code == 401
    assert client.get("/api/v1/zones", headers={"X-API-Key": "fictional-key"}).status_code == 200


def test_rate_limit(monkeypatch):
    monkeypatch.setenv(security.RATE_VARIABLE, "2")
    codes = [client.get("/api/v1/zones").status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_window_expires():
    now = [0.0]
    limiter = security.RateLimiter(clock=lambda: now[0])
    assert limiter.allow("a", 1) and not limiter.allow("a", 1) and limiter.allow("b", 1)
    now[0] = 60.0
    assert limiter.allow("a", 1)


def test_large_body_and_foreign_host_are_refused():
    body = b"x" * (security.MAX_BODY_BYTES + 1)
    assert client.post("/api/v1/scenarios", content=body).status_code == 413
    assert client.get("/api/v1/zones", headers={"Host": "attacker.example"}).status_code == 400


def test_database_text_in_identifier_is_not_executed():
    status = client.get("/api/v1/indicators?zone=x';DROP TABLE zone;--").status_code
    if status == 503:
        pytest.skip("prepared tables not available (no data in the repository)")
    assert status == 404
