"""Online check of the conformal prediction intervals.

At each backtest origin, intervals are built from the ensemble's errors on *earlier* forecasts whose target
month had already happened (same series, same horizon), exactly as they would be in production. We then
record whether the realised inflation rate fell inside. A rolling window (last N realised errors) is compared
with an expanding window: after a regime change, recent errors may describe the future better.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import RESULTS

MIN_ERRORS = 8


def online_coverage(bt: pd.DataFrame, model: str = "ensemble", window: int | None = None) -> pd.DataFrame:
    d = bt[bt.model == model].dropna(subset=["actual"]).assign(err=lambda x: x.actual - x.forecast)
    out = []
    for (series, h), g in d.groupby(["series", "h"]):
        g = g.sort_values("origin")
        for _, r in g.iterrows():
            past = g[g.target <= r.origin].err
            if window:
                past = past.iloc[-window:]
            if len(past) < MIN_ERRORS:
                continue
            q = np.quantile(past, [0.025, 0.1, 0.9, 0.975])
            out.append({"series": series, "h": h, "origin": r.origin, "target": r.target,
                        "in80": q[1] <= r.err <= q[2], "in95": q[0] <= r.err <= q[3], "width80": q[2] - q[1]})
    return pd.DataFrame(out)


def main():
    bt = pd.read_parquet(RESULTS / "backtest.parquet")
    res = []
    for name, win in [("expanding", None), ("rolling 20", 20)]:
        c = online_coverage(bt, window=win).assign(window=name)
        c["period"] = np.where((c.target >= "2021-07-01") & (c.target <= "2023-12-01"), "2021-23 surge", "other")
        res.append(c)
    c = pd.concat(res)
    summ = c.groupby(["window", "period"])[["in80", "in95", "width80"]].mean().round(3)
    allp = c.groupby("window")[["in80", "in95", "width80"]].mean().round(3)
    allp.index = pd.MultiIndex.from_product([allp.index, ["all"]], names=["window", "period"])
    summ = pd.concat([summ, allp]).sort_index()
    summ.to_csv(RESULTS / "interval_coverage.csv")
    by_series = c[c.window == "expanding"].groupby("series")[["in80", "in95"]].mean().round(3)
    by_series.to_csv(RESULTS / "interval_coverage_by_series.csv")
    print(summ.to_string())
    print(by_series.to_string())


if __name__ == "__main__":  # pragma: no cover
    main()
