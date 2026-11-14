"""Data contracts for the monthly panel: fail loudly if a source changes shape."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import AGGREGATES, CATEGORIES


class ContractError(ValueError):
    pass


def _check(cond, msg):
    if not cond:
        raise ContractError(msg)


def validate_panel(panel: pd.DataFrame, weights: pd.DataFrame) -> pd.DataFrame:
    cpi = [f"cpi_{k}" for k in list(CATEGORIES) + list(AGGREGATES)]
    _check(set(cpi) <= set(panel.columns), "missing CPI columns")
    months = pd.date_range(panel.index.min(), panel.index.max(), freq="MS")
    _check(len(months) == len(panel), "gaps in the monthly index")
    body = panel.loc[:, cpi].dropna(how="all")
    _check(body.notna().all().all(), "CPI gaps inside the sample")
    _check((body > 0).all().all(), "non-positive CPI index")
    # a CPI class index moving more than 15% in one month would be a parsing or rebasing error
    jump = np.log(body).diff().abs().max()
    _check((jump < 0.15).all(), f"implausible monthly CPI moves: {jump[jump >= 0.15].to_dict()}")
    # weights: the 11 classes add up to the two aggregates every year
    food = weights[[k for k, v in CATEGORIES.items() if v[0].startswith("01.1.")]].sum(axis=1)
    allc = weights[list(CATEGORIES)].sum(axis=1)
    rec = weights.loc[weights.index >= 2001]
    _check(((food - weights["food"]).loc[rec.index].abs() < 0.6).all(), "class weights don't sum to food")
    _check(((allc - weights["food_bev"]).loc[rec.index].abs() < 0.6).all(), "class weights don't sum to food & bev")
    named = ("energy_gbp", "fert_gbp", "agri_gbp", "usd_per_gbp")
    drivers = [c for c in panel.columns if c.startswith("cost_") or c in named]
    _check(panel.loc[:, drivers].notna().all().all(), "gaps in driver series")
    return panel
