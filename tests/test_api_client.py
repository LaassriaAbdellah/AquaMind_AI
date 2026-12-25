"""V09-03: the screen's API reading; values are fictional."""

import pytest

from aquamind.dashboard import api_client
from aquamind.dashboard.data import DataUnavailable


def test_unset_means_files(monkeypatch):
    monkeypatch.delenv(api_client.VARIABLE, raising=False)
    assert api_client.api_url() is None


@pytest.mark.parametrize("url", ["http://example.com", "file:///x", "https://127.0.0.1:1"])
def test_only_a_local_api_is_accepted(monkeypatch, url):
    monkeypatch.setenv(api_client.VARIABLE, url)
    with pytest.raises(DataUnavailable):
        api_client.api_url()


def test_fetch_parses_dates_and_reports_failures():
    frame = api_client.fetch_dams("x", lambda url: {"items": [{"date": "2000-01-02"}]})
    assert frame["date"].iloc[0].day == 2

    def down(url):
        raise OSError("fictional")

    with pytest.raises(DataUnavailable):
        api_client.fetch_dams("x", down)
