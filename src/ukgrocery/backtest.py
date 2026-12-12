"""Rolling-origin backtest for every CPI food class and the two aggregates.

Quarterly origins from March 2010 to the latest month with a realised outcome; each origin forecasts the
annual inflation rate 1–12 months ahead using only data available at the origin.

The aggregates are forecast two ways:
  direct     the same models applied to the aggregate index
  bottom-up  class forecasts combined with that year's CPI weights (Σ w·π / Σ w)
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from .config import CATEGORIES, PANEL, RESULTS, WEIGHTS
from .models import ALL_SERIES, MODELS, forecast_all, yoy

FOOD_CLASSES = [k for k, v in CATEGORIES.items() if v[0].startswith("01.1.")]


def load_panel() -> pd.DataFrame:
    return pd.read_csv(PANEL, index_col=0, parse_dates=True)


def bottom_up(fc: dict[str, dict[str, np.ndarray]], weights: pd.DataFrame, origin: pd.Timestamp,
              classes: list[str]) -> dict[str, np.ndarray]:
    w = weights.loc[origin.year, classes]
    w = w / w.sum()
    return {m: sum(w[c] * fc[c][m] for c in classes) for m in MODELS}


def run_origin(origin: pd.Timestamp) -> pd.DataFrame:
    panel = load_panel()
    weights = pd.read_csv(WEIGHTS, index_col=0)
    H = 12
    fc = {k: forecast_all(panel, k, origin, H) for k in ALL_SERIES}
    fc["food_bu"] = bottom_up(fc, weights, origin, FOOD_CLASSES)
    fc["food_bev_bu"] = bottom_up(fc, weights, origin, list(CATEGORIES))
    rows = []
    months = pd.date_range(origin + pd.offsets.MonthBegin(), periods=H, freq="MS")
    for key, d in fc.items():
        actual = yoy(panel[f"cpi_{key.replace('_bu', '')}"]).reindex(months).to_numpy()
        for m, v in d.items():
            rows.append(pd.DataFrame({"origin": origin, "h": np.arange(1, H + 1), "target": months, "series": key,
                                      "model": m, "forecast": v, "actual": actual}))
    return pd.concat(rows, ignore_index=True)


def summarise(bt: pd.DataFrame) -> pd.DataFrame:
    d = bt.dropna(subset=["actual"]).assign(err=lambda x: x.forecast - x.actual)
    d["period"] = np.where((d.target >= "2021-07-01") & (d.target <= "2023-12-01"), "2021-23 surge", "other")
    g = d.groupby(["series", "model"])
    s = pd.DataFrame({"RMSE": g.err.apply(lambda e: np.sqrt(np.mean(e ** 2))), "MAE": g.err.apply(lambda e: e.abs().mean()),
                      "bias": g.err.mean(), "n": g.size()})
    for per in ["2021-23 surge", "other"]:
        s[f"RMSE_{per}"] = d[d.period == per].groupby(["series", "model"]).err.apply(lambda e: np.sqrt(np.mean(e ** 2)))
    rw = s.xs("rw", level="model")["RMSE"]
    s["rel_RMSE_vs_rw"] = s["RMSE"] / s.index.get_level_values("series").map(rw).to_numpy()
    return s.reset_index()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", default="2010-03-01")
    ap.add_argument("--step", type=int, default=3)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    panel = load_panel()
    last = panel["cpi_food"].last_valid_index() - pd.DateOffset(months=1)
    origins = pd.date_range(a.first, last, freq=f"{a.step}MS")
    with ProcessPoolExecutor(a.workers) as ex:
        bt = pd.concat(list(ex.map(run_origin, origins)), ignore_index=True)
    RESULTS.mkdir(exist_ok=True)
    bt.to_parquet(RESULTS / "backtest.parquet", index=False)
    s = summarise(bt)
    s.to_csv(RESULTS / "backtest_summary.csv", index=False)
    hz = (bt.dropna(subset=["actual"]).assign(se=lambda x: (x.forecast - x.actual) ** 2)
          .groupby(["series", "model", "h"]).se.mean().pow(0.5).rename("RMSE").reset_index())
    hz.to_csv(RESULTS / "backtest_by_horizon.csv", index=False)
    print(s.pivot(index="series", columns="model", values="rel_RMSE_vs_rw").round(2).to_string())
    print(s.pivot(index="series", columns="model", values="RMSE_2021-23 surge").round(2).to_string())


if __name__ == "__main__":  # pragma: no cover
    main()
