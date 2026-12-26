"""V10-01/02: references, abstention and equality with the existing functions."""

import json

import pytest

from aquamind.agent import retrieval, tools
from aquamind.config import PROJECT_ROOT
from aquamind.dashboard import data
from aquamind.scenarios.export import to_payload
from aquamind.scenarios.inputs import scenario_from_dict
from aquamind.scenarios.solver import solve


@pytest.fixture
def tables():
    try:
        return tools.bundle()
    except data.DataUnavailable as error:
        pytest.skip(str(error))


@pytest.mark.parametrize("query, source", [
    ("SPI calibration reference period 1981 2010", "docs/spi3_method.md"),
    ("Ridge drought recall limits", "docs/model_card.md"),
    ("persistence held-out cell", "docs/v07_03_checks.md")])
def test_retrieval_returns_referenced_passages(query, source):
    found = retrieval.search(query, retrieval.passages())
    assert source in [p["source"] for p in found]
    assert all(p["section"] and p["date"] and p["sha256"] for p in found)


@pytest.mark.parametrize("query", ["recette couscous marocain", "football world cup", "", "de la"])
def test_retrieval_abstains(query):
    assert retrieval.search(query, retrieval.passages()) == []


def test_unknown_tool_or_argument_is_refused():
    assert not tools.call("delete_everything", {})["ok"]
    assert not tools.call("get_forecast", {})["ok"]
    assert not tools.call("get_zone_status", {"sql": "drop"})["ok"]
    assert not tools.call("run_scenario", {"payload": {"supply_m3": -1}})["ok"]


def test_scenario_equals_the_solver():
    demo = json.loads((PROJECT_ROOT / "configs/demo_scenario.json").read_text(encoding="utf-8"))
    reply = tools.call("run_scenario", {"payload": demo})
    assert reply["data"] == to_payload(solve(scenario_from_dict(demo)))


def test_numbers_match_tables_and_missing_periods_abstain(tables):
    latest = tools.call("get_zone_status", {})["data"]
    assert latest["spi3"] == pytest.approx(tables.drought["spi3"].iloc[-1])
    forecast = tools.call("get_forecast", {"target_month": "2024-12"})["data"]
    assert forecast["spi3_pred"] == tables.forecast["spi3_pred"].iloc[-1]
    assert not tools.call("get_forecast", {"target_month": "2027-01"})["ok"]
    assert not tools.call("get_zone_status", {"month": "2030-01"})["ok"]
    assert not tools.call("get_zone_status", {"zone": "nope"})["ok"]
