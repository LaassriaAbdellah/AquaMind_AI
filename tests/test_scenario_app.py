"""M05-03/04: screen, exports and solver integration. All values are SCÉNARIO FICTIF."""

import io
import json

import pandas as pd
import pytest

from aquamind.config import PROJECT_ROOT
from aquamind.dashboard import data, views
from aquamind.dashboard.scenario_view import PERIOD, SECTORS, SUPPLY_M3, volume
from aquamind.scenarios.export import to_frame, to_json_bytes, to_payload, write_scenario
from aquamind.scenarios.inputs import scenario_from_dict
from aquamind.scenarios.solver import solve
from test_dashboard import metric_values, open_page

DEMO = json.loads((PROJECT_ROOT / "configs/demo_scenario.json").read_text(encoding="utf-8"))


def demo(**changes):
    return solve(scenario_from_dict({**DEMO, **changes}))


def test_demo_scenario_deficit_and_constraints():
    result = demo()
    assert result.scenario.supply_m3 == 100_000
    assert sum(s.demand_m3 for s in result.scenario.sectors) == 125_000
    for plan in (result.reference, result.optimized):
        assert plan.total_deficit_m3 >= 25_000 - 1e-6
        assert plan.total_allocation_m3 <= 100_000 + 1e-6
        for sector, allocation in zip(result.scenario.sectors, plan.allocation_m3):
            assert sector.minimum_m3 - 1e-6 <= allocation <= sector.demand_m3 + 1e-6


def test_form_defaults_are_the_demo_file():
    assert SUPPLY_M3 == DEMO["supply_m3"]
    assert [d.isoformat() for d in PERIOD] == [DEMO["period_start"], DEMO["period_end"]]
    assert [(k, v[1], v[2], v[3]) for k, v in SECTORS.items()] == [
        (s["sector_id"], s["demand_m3"], s["minimum_m3"], s["weight"]) for s in DEMO["sectors"]]


def test_screen_works_without_data_and_matches_the_solver(monkeypatch):
    monkeypatch.setattr(data, "load_dashboard_data", lambda: pytest.fail("scenario screen read observed data"))
    app = open_page(views.PAGES[4])
    result = demo()
    assert "SCÉNARIO FICTIF" in app.error[0].value
    shown = metric_values(app)
    assert shown["Déficit total (m³)"] == volume(result.optimized.total_deficit_m3)
    assert shown["Pondéré, référence"] == volume(result.reference.weighted_deficit)
    assert shown["Pondéré, optimisé"] == volume(result.optimized.weighted_deficit)
    assert app.dataframe[0].value["Pondérée (m³)"].tolist() == [volume(v) for v in result.optimized.allocation_m3]


def test_screen_infeasible_and_bad_period_show_no_allocation():
    app = open_page(views.PAGES[4])
    app.number_input(key="scn_supply").set_value(10_000.0).run()
    assert any("infaisable" in item.value for item in app.error)
    assert not app.metric and not app.dataframe
    app.date_input(key="scn_end").set_value(pd.Timestamp("2027-06-01").date()).run()
    assert not app.exception and any("précède" in item.value for item in app.warning)


def test_exports_are_complete_and_recomputable(tmp_path):
    result = demo()
    payload = json.loads(to_json_bytes(result))
    assert payload["label"] == "SCÉNARIO FICTIF" and payload["kind"] == "simulation"
    inputs = {key: payload[key] for key in ("period_start", "period_end", "supply_m3")}
    inputs["sectors"] = [{k: s[k] for k in ("sector_id", "demand_m3", "minimum_m3", "weight")}
                         for s in payload["sectors"]]
    assert to_payload(solve(scenario_from_dict(inputs))) == payload
    frame = pd.read_csv(io.BytesIO(data.to_csv_bytes(to_frame(result))), encoding="utf-8-sig")
    assert len(frame) == 3
    required = ["scenario_id", "kind", "label", "status", "units", "supply_m3", "demand_m3", "minimum_m3",
                "weight", "allocation_m3", "deficit_m3", "reference_allocation_m3", "total_deficit_m3"]
    assert frame[required].notna().all().all()
    path = write_scenario(result, tmp_path)
    assert write_scenario(result, tmp_path) == path and path.stem == payload["scenario_id"]
    path.write_bytes(b"other")
    with pytest.raises(FileExistsError):
        write_scenario(result, tmp_path)


def test_infeasible_export_keeps_parameters_and_null_results():
    payload = to_payload(demo(supply_m3=0))
    assert payload["status"] == "infeasible" and payload["reason"]
    assert payload["totals"] == {"optimized": None, "reference": None}
    assert all(s["allocation_m3"] is None and s["demand_m3"] > 0 for s in payload["sectors"])
