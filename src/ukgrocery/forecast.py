"""Live forecast: annual inflation for every class and the aggregates, 12 months from the latest CPI month,
with prediction intervals from the backtest's own errors and the scenario presets.

Intervals: split-conformal. For each series and horizon the 10th/90th and 2.5th/97.5th percentiles of the
ensemble's backtest errors are added to the point forecast. `src/ukgrocery/calibrate.py` checks this online.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import scenarios
from .backtest import load_panel
from .config import AGGREGATES, CATEGORIES, PANEL, RESULTS, WEIGHTS  # noqa: F401
from .models import ALL_SERIES, forecast_all, yoy

MODEL = "ensemble"
LABELS = {**{k: v[1] for k, v in CATEGORIES.items()}, **{k: v[1] for k, v in AGGREGATES.items()}}


def error_quantiles(bt: pd.DataFrame, model: str = MODEL) -> pd.DataFrame:
    e = bt[(bt.model == model)].dropna(subset=["actual"]).assign(err=lambda d: d.actual - d.forecast)
    q = e.groupby(["series", "h"]).err.quantile([0.025, 0.1, 0.9, 0.975]).unstack()
    q.columns = ["q025", "q10", "q90", "q975"]
    return q.reset_index()


def main():
    panel = load_panel()
    origin = panel["cpi_food"].last_valid_index()
    bt = pd.read_parquet(RESULTS / "backtest.parquet")
    eq = error_quantiles(bt)
    months = pd.date_range(origin + pd.offsets.MonthBegin(), periods=12, freq="MS")
    rows = []
    for k in ALL_SERIES:
        f = forecast_all(panel, k, origin)
        d = pd.DataFrame({"series": k, "label": LABELS[k], "h": np.arange(1, 13), "month": months, "forecast": f[MODEL]})
        for m in ["rw", "ar", "sarima", "adl"]:
            d[m] = f[m]
        rows.append(d)
    fc = pd.concat(rows, ignore_index=True).merge(eq, on=["series", "h"], how="left")
    fc["lo80"], fc["hi80"] = fc.forecast + fc.q10, fc.forecast + fc.q90
    fc["lo95"], fc["hi95"] = fc.forecast + fc.q025, fc.forecast + fc.q975
    fc = fc.drop(columns=["q025", "q10", "q90", "q975"])
    fc["origin"] = origin
    fc.to_csv(RESULTS / "forecast.csv", index=False)

    hist = pd.DataFrame({k: yoy(panel[f"cpi_{k}"]) for k in ALL_SERIES}).loc["2005":origin]
    hist.stack().rename("actual").rename_axis(["month", "series"]).reset_index().to_csv(RESULTS / "history.csv", index=False)

    w = pd.read_csv(WEIGHTS, index_col=0)
    sc = scenarios.run(fc, w.loc[w.index.max()])
    sc.to_csv(RESULTS / "scenarios.csv", index=False)

    show = fc[fc.h.isin([3, 6, 12])].pivot(index="label", columns="h", values="forecast").round(1)
    print(f"origin {origin:%b %Y}\n", show.to_string())
    s = sc[(sc.series == "food") & (sc.h == 12)][["scenario", "baseline", "delta", "scenario_forecast"]].round(2)
    print(s.to_string(index=False))


if __name__ == "__main__":  # pragma: no cover
    main()
