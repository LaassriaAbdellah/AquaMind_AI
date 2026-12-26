"""V10-02: the only actions of the assistant. Read-only; numbers come from existing functions."""

from datetime import date
from functools import lru_cache

from aquamind.agent import retrieval
from aquamind.dashboard import data as dashboard_data
from aquamind.dashboard import zones_view
from aquamind.scenarios.export import to_payload
from aquamind.scenarios.inputs import ScenarioError, scenario_from_dict
from aquamind.scenarios.solver import solve


class Abstention(Exception):
    """The request cannot be answered from verified data."""


@lru_cache(maxsize=1)
def bundle():
    return dashboard_data.load_dashboard_data()


def _month(value):
    if value is None:
        return None
    try:
        return date.fromisoformat(f"{value}-01").isoformat()
    except (TypeError, ValueError) as error:
        raise Abstention("month expected as YYYY-MM") from error


def get_zone_status(zone=None, month=None):
    """SPI-3 of the MVP point, or of one grid cell, for a month (latest by default)."""
    month = _month(month)
    if zone is None:
        table = dashboard_data.export_drought(bundle().drought, bundle().sources)
        source = "data/processed/drought_monthly.csv"
    else:
        _, _, table, problem = zones_view.load()
        if problem:
            raise Abstention("cell table unavailable")
        table = table[table["grid_id"] == zone]
        source = "data/processed/drought_grid_monthly.csv"
        if table.empty:
            raise Abstention("unknown zone")
    table = table[table["spi3"].notna()]
    row = table[table["month"] == month] if month else table.tail(1)
    if row.empty:
        raise Abstention("no SPI-3 for that month")
    row = row.iloc[-1]
    return {"data": {"zone": row["grid_id"], "month": row["month"], "spi3": float(row["spi3"]),
                     "is_dry": bool(row["spi3"] <= -1), "quality_flag": row["quality_flag"],
                     "kind": "calculated_index"}, "sources": [source]}


def get_forecast(target_month):
    """Archived retrospective prediction only; there is no current forecast."""
    target = _month(target_month)
    if target is None:
        raise Abstention("target month required")
    frame = bundle().forecast
    row = frame[frame["target_month"] == target]
    if row.empty:
        raise Abstention("no archived prediction for that month; no current or future forecast")
    row = row.iloc[0]
    return {"data": {"target_month": target, "spi3_pred": float(row["spi3_pred"]),
                     "observed_spi3": float(row["observed_spi3"]),
                     "kind": "retrospective_prediction", "uncertainty": "not_estimable",
                     "model_version": row["model_version"]},
            "sources": ["data/processed/forecast.csv", "docs/model_card.md"]}


def run_scenario(payload):
    """Fictional allocation, nothing stored and nothing actuated."""
    try:
        result = to_payload(solve(scenario_from_dict(payload)))
    except ScenarioError as error:
        raise Abstention(str(error)) from error
    return {"data": result, "sources": ["SCÉNARIO FICTIF: values given in the request"]}


def retrieve_documents(query):
    if not isinstance(query, str) or not 0 < len(query) <= 500:
        raise Abstention("query of 1 to 500 characters expected")
    found = retrieval.search(query, retrieval.passages())
    if not found:
        raise Abstention("no document passage answers this")
    return {"data": found, "sources": [f"{p['source']} — {p['section']}" for p in found]}


# name -> (function, allowed arguments, required arguments)
TOOLS = {
    "get_zone_status": (get_zone_status, {"zone", "month"}, set()),
    "get_forecast": (get_forecast, {"target_month"}, {"target_month"}),
    "run_scenario": (run_scenario, {"payload"}, {"payload"}),
    "retrieve_documents": (retrieve_documents, {"query"}, {"query"}),
}


def call(name, arguments):
    """Validated dispatch: unknown tools or arguments are refused, never guessed."""
    if name not in TOOLS:
        return {"ok": False, "reason": "unknown tool"}
    function, allowed, required = TOOLS[name]
    if not isinstance(arguments, dict) or not required <= set(arguments) <= allowed:
        return {"ok": False, "reason": "invalid arguments"}
    try:
        return {"ok": True, **function(**arguments)}
    except Abstention as error:
        return {"ok": False, "reason": str(error)}
    except dashboard_data.DataUnavailable:
        return {"ok": False, "reason": "prepared data unavailable"}
