import numpy as np
import pandas as pd

from ukgrocery.config import RESULTS
from ukgrocery.passthrough import local_projection
from ukgrocery.scenarios import PRESETS, class_cost_shock, scenario_delta


def test_local_projection_recovers_a_known_pass_through():
    rng = np.random.default_rng(0)
    n = 300
    idx = pd.date_range("2001-01-01", periods=n, freq="MS")
    dc = rng.normal(0, 3, n)  # monthly % cost shocks
    # true cumulative pass-through: 0.3 spread evenly over months 1..6
    dp = 0.2 + rng.normal(0, 0.2, n)
    for lag in range(1, 7):
        dp[lag:] += 0.05 * dc[:-lag]
    p = pd.DataFrame(index=idx)
    p["cpi_test"] = 100 * np.exp(np.cumsum(dp) / 100)
    p["cost_test"] = 100 * np.exp(np.cumsum(dc) / 100)
    p["energy_gbp"] = 100 * np.exp(np.cumsum(rng.normal(0, 3, n)) / 100)
    p["usd_per_gbp"] = 1.4 * np.exp(np.cumsum(rng.normal(0, 1, n)) / 100)
    # the LP measures cost in US$: cost_test (assumed £) x US$/£
    p["cost_test"] = p["cost_test"] / p["usd_per_gbp"]
    lp = local_projection(p, "test", h_max=10)
    b = lp[lp.shock == "cost"].set_index("h").beta
    assert abs(b.loc[0]) < 0.05
    assert abs(b.loc[8] - 0.30) < 0.06


def test_zero_shock_means_zero_change():
    lp = pd.read_csv(RESULTS / "lp_passthrough.csv")
    lp = lp[lp["sample"] == "2002-2026"]
    assert np.allclose(scenario_delta(lp, "meat", {}), 0)


def test_scenarios_are_linear_in_the_shock():
    lp = pd.read_csv(RESULTS / "lp_passthrough.csv")
    lp = lp[lp["sample"] == "2002-2026"]
    a = scenario_delta(lp, "bread_cereals", {"grains": 10})
    b = scenario_delta(lp, "bread_cereals", {"grains": 10, "energy": 10})
    c = scenario_delta(lp, "bread_cereals", {"energy": 10})
    assert np.allclose(b, a + c)


def test_class_cost_shock_only_hits_its_own_drivers():
    assert class_cost_shock("bread_cereals", {"coffee_tea": 50}) == 0
    assert class_cost_shock("bread_cereals", {"grains": 20}) > 0
    assert all(isinstance(v, dict) for v in PRESETS.values())
