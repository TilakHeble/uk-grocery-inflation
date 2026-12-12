"""Build the monthly modelling panel: CPI by food class, and each class's cost drivers in sterling.

UK shoppers pay in pounds, so every World Bank dollar price is converted at the month's average
US$/£ rate. Each CPI class gets a *cost index*: the geometric mean of its commodity drivers, each
rebased to 2015 = 100 (so a 10% rise in any one driver moves the index by 10% / number of drivers).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import CATEGORIES, ENERGY, FERTILISER, PANEL, PROC, START, WB_COLUMNS, WEIGHTS
from .contracts import validate_panel
from .ingest import load_awe, load_commodities, load_cpi, load_fx, load_weights


def _geo_index(prices: pd.DataFrame) -> pd.Series:
    """Geometric mean of series rebased to their 2015 average = 100; ignores missing drivers per month."""
    base = prices.loc["2015"].mean()
    logs = np.log(prices / base * 100)
    return np.exp(logs.mean(axis=1, skipna=True))


def build() -> tuple[pd.DataFrame, pd.DataFrame]:
    cpi = load_cpi().add_prefix("cpi_")
    w = load_weights()
    com = load_commodities()
    fx = load_fx()
    awe = load_awe()

    gbp = com.div(fx["usd_per_gbp"], axis=0).dropna(how="all")
    panel = pd.concat([cpi, fx, awe], axis=1)
    panel = panel.join(gbp.add_suffix("_gbp"))
    for key, (_, _, drivers) in CATEGORIES.items():
        panel[f"cost_{key}"] = _geo_index(gbp[drivers])
    panel["energy_gbp"] = _geo_index(gbp[ENERGY])
    panel["fert_gbp"] = _geo_index(gbp[FERTILISER])
    food_commodities = sorted({d for v in CATEGORIES.values() for d in v[2]} - set(FERTILISER))
    panel["agri_gbp"] = _geo_index(gbp[food_commodities])

    last = min(panel["cpi_food"].last_valid_index(), panel["usd_per_gbp"].last_valid_index())
    end = max(panel["cpi_food"].last_valid_index(), com.index.max())
    panel = panel.loc[START:end]
    # earnings are published ~6 weeks after the month: carry the last value forward to the latest month
    panel["awe"] = panel["awe"].ffill()
    panel.attrs["last_cpi"] = str(last.date())
    validate_panel(panel.loc[:panel["cpi_food"].last_valid_index()], w)
    return panel, w


def main() -> None:
    PROC.mkdir(parents=True, exist_ok=True)
    panel, w = build()
    panel.to_csv(PANEL)
    w.loc[2001:].to_csv(WEIGHTS)
    print(f"panel {panel.shape}: {panel.index.min():%b %Y} – {panel.index.max():%b %Y}; "
          f"CPI to {panel['cpi_food'].last_valid_index():%b %Y}; drivers {len(WB_COLUMNS)} commodities")


if __name__ == "__main__":  # pragma: no cover
    main()
