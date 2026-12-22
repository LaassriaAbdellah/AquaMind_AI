"""M05-02 solver checks. All values are SCÉNARIO FICTIF."""

from datetime import date

import numpy as np
import pytest

from aquamind.scenarios.inputs import Scenario, Sector
from aquamind.scenarios.solver import solve


def scenario(supply, *sectors):
    return Scenario(date(2027, 1, 1), date(2027, 1, 31), supply,
                    tuple(Sector(chr(97 + i), *values) for i, values in enumerate(sectors)))


def test_analytic_solution_and_reference():
    result = solve(scenario(100_000, (40_000, 30_000, 5), (70_000, 20_000, 2), (15_000, 5_000, 3)))
    assert result.status == "feasible"
    # Residual 45 000 m3: the two heaviest sectors are filled first.
    assert result.optimized.allocation_m3 == pytest.approx((40_000, 45_000, 15_000))
    assert result.optimized.total_deficit_m3 == pytest.approx(25_000)
    assert result.optimized.weighted_deficit == pytest.approx(50_000)
    share = 45_000 / 70_000
    assert result.reference.allocation_m3 == pytest.approx(
        (30_000 + 10_000 * share, 20_000 + 50_000 * share, 5_000 + 10_000 * share))


def test_random_scenarios_respect_constraints_and_match_greedy_optimum():
    generator = np.random.default_rng(5)
    for _ in range(200):
        demand = generator.uniform(0, 1e6, 5)
        minimum = demand * generator.uniform(0, 0.6, 5)
        weight = generator.integers(0, 4, 5).astype(float)
        supply = float(minimum.sum() + generator.uniform(0, 1.2) * (demand.sum() - minimum.sum()))
        result = solve(scenario(supply, *zip(demand.tolist(), minimum.tolist(), weight.tolist())))
        left, best = min(supply, demand.sum()) - minimum.sum(), minimum.copy()
        for index in np.argsort(-weight):
            best[index] += min(left, demand[index] - minimum[index])
            left -= best[index] - minimum[index]
        for plan in (result.reference, result.optimized):
            allocation = np.array(plan.allocation_m3)
            assert (allocation >= minimum - 1e-6).all() and (allocation <= demand + 1e-6).all()
            assert allocation.sum() <= supply + 1e-6
            assert allocation.sum() == pytest.approx(min(supply, demand.sum()))
        assert result.optimized.weighted_deficit == pytest.approx(weight @ (demand - best), abs=1e-3)
        assert result.optimized.weighted_deficit <= result.reference.weighted_deficit + 1e-3


def test_equal_weights_share_proportionally_whatever_the_order():
    first, second = (80, 0, 1), (20, 0, 1)
    result = solve(scenario(50, first, second))
    assert result.optimized.allocation_m3 == pytest.approx((40, 10))
    assert solve(scenario(50, second, first)).optimized.allocation_m3 == pytest.approx((10, 40))


def test_surplus_zero_supply_zero_demand_and_zero_weight():
    surplus = solve(scenario(500, (80, 10, 0), (20, 0, 1))).optimized
    assert surplus.allocation_m3 == pytest.approx((80, 20))
    assert surplus.unused_supply_m3 == pytest.approx(400)
    assert solve(scenario(0, (80, 0, 1))).optimized.allocation_m3 == (0.0,)
    assert solve(scenario(10, (0, 0, 1))).optimized.total_deficit_m3 == 0.0


def test_decimal_minima_equal_to_supply_stay_feasible():
    result = solve(scenario(0.3, (1, 0.1, 1), (1, 0.2, 1)))  # 0.1 + 0.2 > 0.3 in binary
    assert result.status == "feasible"
    assert result.optimized.allocation_m3 == pytest.approx((0.1, 0.2))


@pytest.mark.parametrize("supply, sector, message", [
    (10, (80, 20, 1), "somme des minima"),
    (100, (10, 20, 1), "supérieur à la demande"),
])
def test_infeasible_scenario_has_a_reason_and_no_allocation(supply, sector, message):
    result = solve(scenario(supply, sector))
    assert result.status == "infeasible" and message in result.reason
    assert result.reference is None and result.optimized is None
