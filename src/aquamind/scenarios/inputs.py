"""Scenario inputs: hypothetical volumes entered by a user, never observations."""

from dataclasses import dataclass
from datetime import date, datetime
import math
import re

MAX_VOLUME_M3 = 1e12
MAX_WEIGHT = 1000.0


class ScenarioError(ValueError):
    """An input is missing or meaningless; no calculation is attempted."""


@dataclass(frozen=True)
class Sector:
    sector_id: str
    demand_m3: float
    minimum_m3: float
    weight: float


@dataclass(frozen=True)
class Scenario:
    """One period, one hypothetical supply and the sectors sharing it."""

    period_start: date
    period_end: date
    supply_m3: float
    sectors: tuple[Sector, ...]


def _number(value, label: str, maximum: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ScenarioError(f"{label} : nombre fini attendu")
    if value < 0:
        raise ScenarioError(f"{label} : valeur négative interdite")
    if value > maximum:
        raise ScenarioError(f"{label} : valeur supérieure à la limite {maximum:g}")
    return float(value) + 0.0  # normalises -0.0


def validate_scenario(scenario: Scenario) -> Scenario:
    """Return a normalised copy. A minimum above demand or supply is infeasibility, not an input error."""
    for label, day in (("Début de période", scenario.period_start), ("Fin de période", scenario.period_end)):
        if not isinstance(day, date) or isinstance(day, datetime):
            raise ScenarioError(f"{label} : date attendue")
    if scenario.period_end < scenario.period_start:
        raise ScenarioError("La fin de période précède son début")
    if not scenario.sectors:
        raise ScenarioError("Au moins un secteur est requis")
    sectors = []
    for sector in scenario.sectors:
        name = sector.sector_id
        if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            raise ScenarioError(f"Identifiant de secteur invalide : {name!r}")
        sectors.append(Sector(name, _number(sector.demand_m3, f"Demande ({name})", MAX_VOLUME_M3),
                              _number(sector.minimum_m3, f"Minimum ({name})", MAX_VOLUME_M3),
                              _number(sector.weight, f"Poids ({name})", MAX_WEIGHT)))
    if len({s.sector_id for s in sectors}) != len(sectors):
        raise ScenarioError("Chaque identifiant de secteur doit être unique")
    return Scenario(scenario.period_start, scenario.period_end,
                    _number(scenario.supply_m3, "Offre", MAX_VOLUME_M3), tuple(sectors))


def scenario_from_dict(payload: dict) -> Scenario:
    """Read the documented JSON input format; unknown or missing fields are refused."""
    fields = {"period_start", "period_end", "supply_m3", "sectors"}
    sector_fields = {"sector_id", "demand_m3", "minimum_m3", "weight"}
    if not isinstance(payload, dict) or set(payload) != fields or not isinstance(payload["sectors"], list):
        raise ScenarioError(f"Champs attendus : {', '.join(sorted(fields))}")
    if any(not isinstance(item, dict) or set(item) != sector_fields for item in payload["sectors"]):
        raise ScenarioError(f"Champs attendus par secteur : {', '.join(sorted(sector_fields))}")
    try:
        start, end = (date.fromisoformat(payload[key]) for key in ("period_start", "period_end"))
    except (TypeError, ValueError) as error:
        raise ScenarioError("Dates attendues au format AAAA-MM-JJ") from error
    return validate_scenario(Scenario(start, end, payload["supply_m3"],
                                      tuple(Sector(**item) for item in payload["sectors"])))
