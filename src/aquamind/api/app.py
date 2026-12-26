"""V09-02: the same numbers as the dashboard, over a local HTTP API.

Run: python -m uvicorn aquamind.api.app:app --host 127.0.0.1 --port 8000
Keep it on 127.0.0.1. Set AQUAMIND_API_KEY to require an X-API-Key header.
"""

from datetime import date
from functools import lru_cache
import json
import logging
import os
import time

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictFloat, StrictStr

from aquamind.api import security
from aquamind.dashboard import data as dashboard_data
from aquamind.dashboard import zones_view
from aquamind.scenarios.export import to_payload
from aquamind.scenarios.inputs import ScenarioError, scenario_from_dict
from aquamind.scenarios.solver import solve
from aquamind.serialize import CELL_COLUMNS, records

app = FastAPI(title="AquaMind AI", version="1",
              description="Read-only research prototype. Not an operating or warning system.")


logger = logging.getLogger("aquamind.api")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def data_source() -> str:
    """'files' (default) or 'db'. No silent fallback from one to the other."""
    value = os.environ.get("AQUAMIND_API_SOURCE", "files")
    if value not in ("files", "db"):
        raise RuntimeError("AQUAMIND_API_SOURCE must be 'files' or 'db'")
    return value


@app.middleware("http")
async def log_request(request: Request, call_next):
    # Path only: no query string, body, header or connection setting is logged.
    started = time.perf_counter()
    response = security.refusal(request) or await call_next(request)
    response.headers["X-Data-Source"] = data_source()
    logger.info("%s %s %s %.0fms source=%s", request.method, request.url.path,
                response.status_code, (time.perf_counter() - started) * 1000, data_source())
    return response


app.add_middleware(TrustedHostMiddleware, allowed_hosts=security.ALLOWED_HOSTS)


def from_database(table, identifier=None, limits=(None, None), unknown="unknown identifier"):
    try:
        from aquamind.db import read

        items = read.records(table, identifier, *limits)
    except Exception as error:  # driver, password or server: same answer, type only in the log
        logger.error("database read failed: %s", type(error).__name__)
        raise HTTPException(503, "database unavailable") from error
    if items is None:
        raise HTTPException(404, unknown)
    return items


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


def tables():
    return None if data_source() == "db" else bundle()


@lru_cache(maxsize=1)
def cell_table():
    _, _, table, problem = zones_view.load()
    if problem:
        raise dashboard_data.DataUnavailable(problem)
    return table


def cells() -> list[dict]:
    zones = json.loads(zones_view.ZONES.read_text(encoding="utf-8"))["features"]
    return [z["properties"] for z in zones]


def data_point_id() -> str:
    """Identifier of the MVP point, as written by M01."""
    return "marrakech_31.6_-8.0"


@app.get("/api/v1/status")
def status():
    """Data source, model version and state of the imported data."""
    root = zones_view.PROJECT_ROOT
    model = json.loads((root / "configs" / "frozen_model.json").read_text(encoding="utf-8"))
    result = {"data_source": data_source(), "model_version": model.get("model_version")}
    try:
        if data_source() == "db":
            from aquamind.db import read

            result.update(state="ok", imported_rows=read.counts())
        else:
            loaded = bundle()
            result.update(state="ok", weather_last=f"{loaded.freshness['weather_last']:%Y-%m-%d}",
                          dams_last=f"{loaded.freshness['dams_last']:%Y-%m-%d}")
    except Exception as error:
        logger.error("status check failed: %s", type(error).__name__)
        result["state"] = "unavailable"
    return result


@app.get("/api/v1/sources")
def sources(data=Depends(tables)):
    if data is None:
        return {"items": from_database("source")}
    wanted = ["source_id", "url", "license"]
    return {"items": records(data.sources[wanted].drop_duplicates())}


@app.get("/api/v1/zones")
def zones():
    return {"items": cells(), "note": "weather grid cells, not the exact basin outline"}


@app.get("/api/v1/indicators")
def indicators(zone: str | None = None, limits=Depends(period), data=Depends(tables)):
    """SPI-3 of the MVP point, or of one grid cell when `zone` is given."""
    if zone is not None and zone not in {c["grid_id"] for c in cells()}:
        raise HTTPException(404, "unknown zone")
    if data is None:
        point = data_point_id()
        items = from_database("drought_monthly", zone or point, limits, "unknown zone")
        return {"kind": "calculated_index", "items": items}
    if zone is None:
        frame = between(data.drought, "month", limits)
        return {"kind": "calculated_index",
                "items": records(dashboard_data.export_drought(frame, data.sources))}
    table = cell_table()
    table = table[table["grid_id"] == zone].assign(date=lambda f: pd.to_datetime(f["month"]))
    table = between(table, "date", limits)
    return {"kind": "calculated_index", "items": records(table[CELL_COLUMNS])}


@app.get("/api/v1/dams")
def dams(dam_id: str | None = Query(None), limits=Depends(period), data=Depends(tables)):
    if data is None:
        items = from_database("dam_observation", dam_id, limits, "unknown dam")
        return {"kind": "observation", "items": items}
    frame = data.dams
    if dam_id is not None:
        if dam_id not in set(frame["dam_id"]):
            raise HTTPException(404, "unknown dam")
        frame = frame[frame["dam_id"] == dam_id]
    frame = between(frame, "date", limits)
    return {"kind": "observation",
            "items": records(dashboard_data.export_dams(frame, data.sources))}


@app.get("/api/v1/forecasts")
def forecasts(limits=Depends(period), data=Depends(tables)):
    """Retrospective predictions filtered on the target month."""
    if data is None:
        items = from_database("forecast", None, limits)
        return {"kind": "retrospective_prediction", "items": items}
    frame = between(data.forecast, "target_month", limits)
    return {"kind": "retrospective_prediction",
            "items": records(dashboard_data.export_forecast(frame, data.sources))}


class ChatIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: StrictStr = Field(min_length=1, max_length=500)


@app.post("/api/v1/chat")
def chat(payload: ChatIn):
    """Assistant with fixed rules and tools; no language model."""
    try:
        from aquamind.agent.graph import ask
    except ImportError as error:
        raise HTTPException(503, "assistant not installed") from error
    return ask(payload.question)


@app.post("/api/v1/scenarios")
def scenarios(payload: ScenarioIn):
    """Fictional allocation; nothing is stored."""
    try:
        scenario = scenario_from_dict(payload.model_dump())
    except ScenarioError as error:
        raise HTTPException(422, str(error)) from error
    return to_payload(solve(scenario))
