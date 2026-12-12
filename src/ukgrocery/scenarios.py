"""Scenario forecasts: what happens to each CPI food class if commodity prices, energy or sterling move?

baseline   the ensemble forecast (uses only information at the origin)
scenario   baseline + the pass-through of a one-off, permanent shock in the month after the origin:

    Δ annual inflation at t+h  =  β_cost(h−1)·s_cost + β_energy(h−1)·s_energy + β_dep(h−1)·s_dep

β are the full-sample local-projection elasticities (passthrough.py); s are log-point shocks. A class's
cost shock is the average of the shocks to its own commodity drivers (its cost index is their geometric
mean). For h ≤ 12 the shock falls entirely inside the 12-month window, so it adds its full cumulative effect.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import CATEGORIES, RESULTS

# commodity groups a user can shock -> World Bank drivers in each group
GROUPS = {
    "grains": ["wheat", "maize", "rice"],
    "vegetable_oils": ["palm_oil", "sunflower_oil", "rapeseed_oil", "soybean_oil"],
    "meat_and_feed": ["beef", "chicken", "lamb", "soybean_meal", "fish_meal"],
    "sugar_cocoa": ["sugar", "cocoa"],
    "coffee_tea": ["coffee_arabica", "coffee_robusta", "tea"],
    "fruit": ["banana", "orange"],
    "fertiliser": ["urea", "dap", "potash"],
}

PRESETS = {
    "Fertiliser +31% (World Bank 2026 projection)": {"fertiliser": 31},
    "Energy +25% (gas and oil)": {"energy": 25},
    "Sterling falls 10% against the dollar": {"sterling": -10},
    "Grains +20%": {"grains": 20},
    "Middle East supply shock (energy +25%, fertiliser +31%, grains +10%)": {"energy": 25, "fertiliser": 31, "grains": 10},
}


def _log_shock(pct: float) -> float:
    return 100 * np.log1p(pct / 100)


def class_cost_shock(key: str, shocks: dict[str, float]) -> float:
    drivers = CATEGORIES[key][2]
    per_driver = {d: 0.0 for d in drivers}
    for g, members in GROUPS.items():
        if g in shocks:
            for d in members:
                if d in per_driver:
                    per_driver[d] = _log_shock(shocks[g])
    return float(np.mean(list(per_driver.values())))


def scenario_delta(lp: pd.DataFrame, key: str, shocks: dict[str, float], H: int = 12) -> np.ndarray:
    """Change in annual inflation (pp) at h = 1..H relative to baseline."""
    b = lp[(lp.series == key) & (lp["sample"] == "2002-2026")].pivot(index="h", columns="shock", values="beta")
    s_cost = class_cost_shock(key, shocks) if key in CATEGORIES else 0.0
    s_en = _log_shock(shocks.get("energy", 0.0))
    s_dep = -_log_shock(shocks.get("sterling", 0.0))  # sterling −10% = depreciation +10%
    hs = np.arange(0, H)
    beta = b.loc[hs]
    return (beta["cost"].to_numpy() * s_cost + beta["energy"].to_numpy() * s_en
            + beta["depreciation"].to_numpy() * s_dep)


def run(baseline: pd.DataFrame, weights_row: pd.Series) -> pd.DataFrame:
    """baseline: live forecast (series, h, month, forecast). Returns every preset for every class + food aggregates."""
    lp = pd.read_csv(RESULTS / "lp_passthrough.csv")
    rows = []
    food_classes = [k for k, v in CATEGORIES.items() if v[0].startswith("01.1.")]
    for name, shocks in PRESETS.items():
        deltas = {k: scenario_delta(lp, k, shocks) for k in CATEGORIES}
        w_food = weights_row[food_classes] / weights_row[food_classes].sum()
        w_all = weights_row[list(CATEGORIES)] / weights_row[list(CATEGORIES)].sum()
        deltas["food"] = sum(w_food[k] * deltas[k] for k in food_classes)
        deltas["food_bev"] = sum(w_all[k] * deltas[k] for k in CATEGORIES)
        for k, d in deltas.items():
            b = baseline[baseline.series == k].sort_values("h")
            rows.append(pd.DataFrame({"scenario": name, "series": k, "h": b.h.to_numpy(), "month": b.month.to_numpy(),
                                      "baseline": b.forecast.to_numpy(), "delta": d,
                                      "scenario_forecast": b.forecast.to_numpy() + d}))
    return pd.concat(rows, ignore_index=True)
