"""V07-04: the screen matches the zone file and the exported table."""

import pytest

from aquamind.dashboard import views, zones_view
from test_dashboard import open_page


def test_screen_opens_with_or_without_local_table():
    app = open_page(views.PAGES[5])
    assert not app.exception
    assert app.title[0].value == "Mailles du bassin"


def test_month_table_and_map_match_sources():
    zones, results, drought, problem = zones_view.load()
    if drought is None:
        pytest.skip(problem)
    month = "2023-08-01"
    table = zones_view.month_table(zones, drought, month)
    expected = drought[drought["month"] == month].set_index("grid_id")["spi3"]
    assert len(table) == len(zones) == expected.size
    assert (table.set_index("grid_id")["spi3"] == expected.loc[table["grid_id"]]).all()
    assert len(zones_view.cell_map(zones, table).data) == len(zones)


def test_colour_is_neutral_at_zero_and_grey_when_missing():
    assert zones_view.colour(0.0) == "rgb(255,255,255)"
    assert zones_view.colour(float("nan")) == "#d9d9d9"
