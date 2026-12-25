"""Fictional NASA POWER export only; no network."""

import pytest

from aquamind.geospatial import climate

SAMPLE = """-BEGIN HEADER-
FICTIONAL
-END HEADER-
YEAR,DOY,T2M,PRECTOTCORR
1981,1,10.0,0.0
1984,366,11.5,-999
"""


def test_parse_converts_day_of_year():
    head, frame = climate.parse_power_csv(SAMPLE)
    assert "FICTIONAL" in head
    assert frame["date"].tolist() == ["19810101", "19841231"]
    assert frame["PRECTOTCORR"].tolist() == ["0.0", "-999"]


def test_parse_rejects_other_content():
    with pytest.raises(ValueError):
        climate.parse_power_csv("<html>error</html>")


def test_request_uses_cell_centre_and_lst():
    url = climate.request_url(-8.125, 31.5)
    assert "longitude=-8.125&latitude=31.5" in url and "time-standard=LST" in url
