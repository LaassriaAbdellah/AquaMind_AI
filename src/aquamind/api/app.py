"""V09-02: the same numbers as the dashboard, over a local HTTP API.

Run: python -m uvicorn aquamind.api.app:app --host 127.0.0.1 --port 8000
No authentication: keep it on 127.0.0.1.
"""

from datetime import date
from functools import lru_cache
import json

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictFloat, StrictStr

from aquamind.dashboard import data as dashboard_data
from aquamind.dashboard import zones_view
from aquamind.scenarios.export import to_payload
from aquamind.scenarios.inputs import ScenarioError, scenario_from_dict
from aquamind.scenarios.solver import solve

app = FastAPI(title="AquaMind AI", version="1",
              description="Read-only research prototype. Not an operating or warning system.")


class SectorIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sector_id: StrictStr
    demand_m3: StrictFloat
    minimum_m3: StrictFloat
    weight: StrictFloat


class ScenarioIn(BaseModel):
    """Hypothetical volumes only."""

    model_config = ConfigDict(extra="forbid")
    period_start: StrictStr
    period_end: StrictStr
    supply_m3: StrictFloat
    sectors: list[SectorIn] = Field(max_length=50)


@lru_cache(maxsize=1)
def bundle():
    """Verified tables, read once per process; restart after rebuilding data."""
    return dashboard_data.load_dashboard_data()


@app.exception_handler(dashboard_data.DataUnavailable)
def unavailable(request: Request, error: Exception):
    return JSONResponse({"detail": "prepared data unavailable or modified; see README.md"}, 503)


@app.exception_handler(RequestValidationError)
def invalid(request: Request, error: RequestValidationError):
    # The rejected input is not echoed back (it may not be valid JSON, e.g. NaN).
    return JSONResponse({"detail": [{"loc": list(e["loc"]), "msg": e["msg"]}
                                    for e in error.errors()]}, 422)


def records(frame: pd.DataFrame) -> list[dict]:
    """Missing values become null, never zero."""
    return json.loads(frame.to_json(orient="records"))


def period(start: date | None = None, end: date | None = None):
    if start and end and end < start:
        raise HTTPException(422, "end precedes start")
    return start, end


def between(frame, column, limits):
    start, end = limits
    if start:
        frame = frame[frame[column] >= pd.Timestamp(start)]
    if end:
        frame = frame[frame[column] <= pd.Timestamp(end)]
    return frame


def cells() -> list[dict]:
    zones = json.loads(zones_view.ZONES.read_text(encoding="utf-8"))["features"]
    return [z["properties"] for z in zones]


@app.get("/api/v1/sources")
def sources(data=Depends(bundle)):
    wanted = ["source_id", "url", "license"]
    return {"items": records(data.sources[wanted].drop_duplicates())}


@app.get("/api/v1/zones")
def zones():
    return {"items": cells(), "note": "weather grid cells, not the exact basin outline"}


@app.get("/api/v1/indicators")
def indicators(zone: str | None = None, limits=Depends(period), data=Depends(bundle)):
    """SPI-3 of the MVP point, or of one grid cell when `zone` is given."""
    if zone is None:
        frame = between(data.drought, "month", limits)
        return {"kind": "calculated_index",
                "items": records(dashboard_data.export_drought(frame, data.sources))}
    if zone not in {c["grid_id"] for c in cells()}:
        raise HTTPException(404, "unknown zone")
    _, _, table, problem = zones_view.load()
    if problem:
        raise HTTPException(503, "cell table unavailable or modified")
    table = table[table["grid_id"] == zone].assign(date=lambda f: pd.to_datetime(f["month"]))
    table = between(table, "date", limits)
    columns = ["grid_id", "month", "rain_mm", "rain_3m_mm", "spi3", "quality_flag", "calibration_id"]
    return {"kind": "calculated_index", "items": records(table[columns])}


@app.get("/api/v1/dams")
def dams(dam_id: str | None = Query(None), limits=Depends(period), data=Depends(bundle)):
    frame = data.dams
    if dam_id is not None:
        if dam_id not in set(frame["dam_id"]):
            raise HTTPException(404, "unknown dam")
        frame = frame[frame["dam_id"] == dam_id]
    frame = between(frame, "date", limits)
    return {"kind": "observation",
            "items": records(dashboard_data.export_dams(frame, data.sources))}


@app.get("/api/v1/forecasts")
def forecasts(limits=Depends(period), data=Depends(bundle)):
    """Retrospective predictions filtered on the target month."""
    frame = between(data.forecast, "target_month", limits)
    return {"kind": "retrospective_prediction",
            "items": records(dashboard_data.export_forecast(frame, data.sources))}


@app.post("/api/v1/scenarios")
def scenarios(payload: ScenarioIn):
    """Fictional allocation; nothing is stored."""
    try:
        scenario = scenario_from_dict(payload.model_dump())
    except ScenarioError as error:
        raise HTTPException(422, str(error)) from error
    return to_payload(solve(scenario))
