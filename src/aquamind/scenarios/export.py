"""Self-contained JSON and CSV exports: every parameter, result, status and unit."""

from dataclasses import asdict
import hashlib
import json
from pathlib import Path

import pandas as pd

from aquamind.scenarios.solver import ScenarioResult

LABEL = "SCÉNARIO FICTIF"
UNITS = "volumes: m3 over the scenario period; weight: dimensionless; weighted_deficit: weight x m3"
TOTALS = ("total_allocation_m3", "unused_supply_m3", "total_deficit_m3", "weighted_deficit")


def scenario_id(result: ScenarioResult) -> str:
    """Identical inputs give the identical identifier."""
    content = json.dumps(asdict(result.scenario), default=str, sort_keys=True, separators=(",", ":"))
    return "scn-" + hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]


def to_payload(result: ScenarioResult) -> dict:
    """Null results, never zeros, when the scenario is infeasible."""
    scenario = result.scenario
    plans = {"": result.optimized, "reference_": result.reference}
    sectors = []
    for index, sector in enumerate(scenario.sectors):
        row = asdict(sector)
        for prefix, plan in plans.items():
            row[f"{prefix}allocation_m3"] = plan.allocation_m3[index] if plan else None
            row[f"{prefix}deficit_m3"] = plan.deficit_m3[index] if plan else None
        sectors.append(row)
    return {
        "scenario_id": scenario_id(result), "kind": "simulation", "label": LABEL,
        "period_start": scenario.period_start.isoformat(), "period_end": scenario.period_end.isoformat(),
        "supply_m3": scenario.supply_m3, "status": result.status, "reason": result.reason,
        "units": UNITS, "sectors": sectors,
        "totals": {name: {key: getattr(plan, key) for key in TOTALS} if plan else None
                   for name, plan in (("optimized", result.optimized), ("reference", result.reference))},
    }


def to_json_bytes(result: ScenarioResult) -> bytes:
    return (json.dumps(to_payload(result), ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def to_frame(result: ScenarioResult) -> pd.DataFrame:
    """One row per sector; scenario parameters and totals repeat so each row stands alone."""
    payload = to_payload(result)
    shared = {key: value for key, value in payload.items() if key not in ("sectors", "totals")}
    for name, totals in payload["totals"].items():
        prefix = "" if name == "optimized" else "reference_"
        shared.update({f"{prefix}{key}": totals[key] if totals else None for key in TOTALS})
    return pd.DataFrame([{**shared, **sector} for sector in payload["sectors"]])


def write_scenario(result: ScenarioResult, directory: Path) -> Path:
    """Write <scenario_id>.json once; an existing different file is never overwritten."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{scenario_id(result)}.json"
    content = to_json_bytes(result)
    if not path.exists():
        with path.open("xb") as handle:
            handle.write(content)
    elif path.read_bytes() != content:
        raise FileExistsError(f"Export différent déjà présent, non remplacé : {path.name}")
    return path
