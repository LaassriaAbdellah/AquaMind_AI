"""Allocate a hypothetical supply; a comparison aid, never an operating decision."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import linprog

from aquamind.scenarios.inputs import Scenario, validate_scenario


@dataclass(frozen=True)
class Allocation:
    """Volumes follow the order of the scenario sectors."""

    allocation_m3: tuple[float, ...]
    deficit_m3: tuple[float, ...]
    total_allocation_m3: float
    unused_supply_m3: float
    total_deficit_m3: float
    weighted_deficit: float


@dataclass(frozen=True)
class ScenarioResult:
    scenario: Scenario
    status: str  # feasible / infeasible
    reason: str
    reference: Allocation | None
    optimized: Allocation | None


def infeasibility_reason(scenario: Scenario) -> str:
    """Empty when every minimum can be served."""
    reasons = [f"{s.sector_id} : minimum ({s.minimum_m3:g} m³) supérieur à la demande ({s.demand_m3:g} m³)"
               for s in scenario.sectors if s.minimum_m3 > s.demand_m3]
    required = sum(s.minimum_m3 for s in scenario.sectors)
    if required > scenario.supply_m3 * (1 + 1e-12) + 1e-9:  # binary rounding only
        reasons.append(f"somme des minima ({required:g} m³) supérieure à l'offre ({scenario.supply_m3:g} m³)")
    return " ; ".join(reasons)


def _proportional(volume: float, gaps: np.ndarray) -> np.ndarray:
    total = gaps.sum()
    return gaps * min(volume / total, 1.0) if total > 0 else np.zeros_like(gaps)


def _summarise(scenario: Scenario, allocation: np.ndarray) -> Allocation:
    demand = np.array([s.demand_m3 for s in scenario.sectors])
    weight = np.array([s.weight for s in scenario.sectors])
    allocation = np.clip(allocation, [s.minimum_m3 for s in scenario.sectors], demand)
    deficit = demand - allocation
    used = float(allocation.sum())
    return Allocation(tuple(allocation.tolist()), tuple(deficit.tolist()), used,
                      max(scenario.supply_m3 - used, 0.0), float(deficit.sum()), float(weight @ deficit))


def _optimise(volume: float, gaps: np.ndarray, weight: np.ndarray) -> np.ndarray:
    """Share `volume` above the minima to minimise the weighted deficit (linear programme).

    The optimum fixes how much each weight level receives but not how sectors of
    equal weight share it. That share is made proportional, so list order never
    decides. Zero-weight sectors receive what the others leave.
    """
    extra = np.zeros_like(gaps)
    if volume <= 0 or gaps.sum() <= 0:
        return extra
    scale, heaviest = gaps.max(), max(weight.max(), 1.0)
    solution = linprog(-weight / heaviest, A_ub=np.ones((1, len(gaps))), b_ub=[volume / scale],
                       bounds=[(0.0, gap / scale) for gap in gaps], method="highs")
    if not solution.success:
        raise RuntimeError(f"Solveur linéaire en échec : {solution.message}")
    raw = solution.x * scale
    for level in np.unique(weight[weight > 0]):
        group = weight == level
        extra[group] = _proportional(raw[group].sum(), gaps[group])
    idle = weight == 0
    extra[idle] = _proportional(max(volume - extra.sum(), 0.0), gaps[idle])
    return extra


def solve(scenario: Scenario) -> ScenarioResult:
    """Proportional reference and weighted optimum under the same supply, demands and minima."""
    scenario = validate_scenario(scenario)
    reason = infeasibility_reason(scenario)
    if reason:
        return ScenarioResult(scenario, "infeasible", reason, None, None)
    minimum = np.array([s.minimum_m3 for s in scenario.sectors])
    gaps = np.array([s.demand_m3 for s in scenario.sectors]) - minimum
    weight = np.array([s.weight for s in scenario.sectors])
    volume = max(min(scenario.supply_m3 - minimum.sum(), gaps.sum()), 0.0)
    return ScenarioResult(scenario, "feasible", "",
                          _summarise(scenario, minimum + _proportional(volume, gaps)),
                          _summarise(scenario, minimum + _optimise(volume, gaps, weight)))
