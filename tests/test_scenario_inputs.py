"""M05-01 input checks. All values are SCÉNARIO FICTIF."""

from dataclasses import replace
from datetime import date

import pytest

from aquamind.scenarios.inputs import (Scenario, ScenarioError, Sector, scenario_from_dict,
                                       validate_scenario)

BASE = Scenario(date(2027, 1, 1), date(2027, 1, 31), 100, (Sector("a", 80, 10, 1), Sector("b", 40, 0, 2)))


@pytest.mark.parametrize("change, message", [
    (dict(supply_m3=-1), "négative"),
    (dict(supply_m3=float("nan")), "nombre fini"),
    (dict(supply_m3=True), "nombre fini"),
    (dict(period_end=date(2026, 12, 31)), "précède"),
    (dict(sectors=()), "Au moins un"),
    (dict(sectors=(Sector("a", -1, 0, 1),)), "négative"),
    (dict(sectors=(Sector("a", 1, -1, 1),)), "négative"),
    (dict(sectors=(Sector("a", 1, 0, -1),)), "négative"),
    (dict(sectors=(Sector("a", 1, 0, 1001),)), "limite"),
    (dict(sectors=(Sector("a", "1", 0, 1),)), "nombre fini"),
    (dict(sectors=(Sector("a", 1, 0, 1), Sector("a", 1, 0, 1))), "unique"),
    (dict(sectors=(Sector("Eau potable", 1, 0, 1),)), "Identifiant"),
])
def test_invalid_input_is_refused_with_a_readable_message(change, message):
    with pytest.raises(ScenarioError, match=message):
        validate_scenario(replace(BASE, **change))


def test_zero_values_and_minimum_above_demand_are_accepted_as_input():
    scenario = replace(BASE, supply_m3=0, sectors=(Sector("a", 0, 5, 0),))
    assert validate_scenario(scenario).sectors[0].minimum_m3 == 5.0


def test_dictionary_format_is_strict():
    payload = {"period_start": "2027-01-01", "period_end": "2027-01-31", "supply_m3": 100,
               "sectors": [{"sector_id": "a", "demand_m3": 80, "minimum_m3": 10, "weight": 1}]}
    assert scenario_from_dict(payload).period_end == date(2027, 1, 31)
    with pytest.raises(ScenarioError, match="Champs attendus"):
        scenario_from_dict({**payload, "extra": 1})
    with pytest.raises(ScenarioError, match="par secteur"):
        scenario_from_dict({**payload, "sectors": [{"sector_id": "a"}]})
    with pytest.raises(ScenarioError, match="AAAA-MM-JJ"):
        scenario_from_dict({**payload, "period_start": "01/01/2027"})
