"""V09-01. Integration tests run only when the local database is up."""

import pytest

psycopg = pytest.importorskip("psycopg")

from aquamind.db import load  # noqa: E402


def test_env_file_is_created_once(tmp_path, monkeypatch):
    monkeypatch.delenv(load.PASSWORD_KEY, raising=False)
    path = tmp_path / ".env"
    assert load.ensure_env(path) and len(load.password(path)) >= 24
    first = path.read_text(encoding="utf-8")
    assert not load.ensure_env(path) and path.read_text(encoding="utf-8") == first


def test_missing_password_is_explicit(tmp_path, monkeypatch):
    monkeypatch.delenv(load.PASSWORD_KEY, raising=False)
    with pytest.raises(RuntimeError):
        load.password(tmp_path / "absent")


@pytest.fixture
def database():
    try:
        connection = load.connect()
    except (RuntimeError, psycopg.OperationalError) as error:
        pytest.skip(f"database not available: {type(error).__name__}")
    with connection:
        yield connection
        connection.rollback()


def test_loaded_rows_are_consistent(database):
    def one(query):
        return database.execute(query).fetchone()[0]

    assert one("SELECT count(*) FROM zone WHERE kind = 'cell'") == 9
    assert one("SELECT count(*) FROM drought_monthly") == 528 * 10
    assert one("SELECT count(*) FROM dam_observation") == 605
    assert one("SELECT count(*) FROM forecast") == 36
    assert one("SELECT count(*) FROM zone c JOIN zone p ON ST_Contains(c.geom, p.geom) "
               "WHERE c.kind = 'cell' AND p.kind = 'point'") == 1


@pytest.mark.parametrize("statement, error", [
    ("INSERT INTO drought_monthly VALUES ('nope', '2000-01-01', 1, 1, 0, 'ok', NULL)",
     "ForeignKeyViolation"),
    ("UPDATE drought_monthly SET rain_mm = -1", "CheckViolation"),
])
def test_constraints_reject_bad_rows(database, statement, error):
    with pytest.raises(getattr(psycopg.errors, error)):
        database.execute(statement)


def test_stored_values_equal_prepared_tables(database):
    _, _, drought, dams, forecast = load.prepared()
    stored = dict(((z, m), v) for z, m, v in database.execute(
        "SELECT zone_id, month, spi3 FROM drought_monthly WHERE spi3 IS NOT NULL"))
    expected = drought.dropna(subset=["spi3"])
    assert stored == dict(zip(zip(expected["zone_id"], expected["month"]), expected["spi3"]))
    total = database.execute("SELECT sum(reserve_mm3) FROM dam_observation").fetchone()[0]
    assert total == pytest.approx(dams["reserve_mm3"].sum())
    total = database.execute("SELECT sum(spi3_pred) FROM forecast").fetchone()[0]
    assert total == pytest.approx(forecast["spi3_pred"].sum())
