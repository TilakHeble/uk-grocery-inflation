"""Forecasting annual inflation for each CPI food class, 1–12 months ahead.

Everything is *direct*: for horizon h we forecast the cumulative log change of the price index from the
origin t to t+h, z = 100·log(P_{t+h}/P_t), then convert it to the annual rate at t+h:

    yoy_{t+h} = z + 100·log(P_t / P_{t+h-12})        (the second term is already known when h < 12)

Models
  rw       annual inflation stays where it is (the benchmark central banks use)
  ar       direct regression on the class's own recent inflation + its seasonal pattern
  sarima   ARIMA(1,1,0)(0,1,1)12 on 100·log(index)
  adl      autoregressive distributed lag: `ar` plus the class's sterling commodity cost index (lags 0–12),
           energy, the exchange rate and wage growth
  ensemble mean of sarima and adl
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd

from .config import CATEGORIES

COST_LAGS = (0, 3, 6, 9, 12)
ENERGY_LAGS = (0, 6, 12)
FX_LAGS = (0, 6)
AWE_LAG = 2  # earnings are published ~6 weeks late


def yoy(s: pd.Series) -> pd.Series:
    return 100 * np.log(s).diff(12)


def seasonal_profile(logp: pd.Series, end: pd.Timestamp, years: int = 8) -> pd.Series:
    """Mean monthly log change by calendar month over the last `years` years to `end`, minus the overall mean."""
    d = logp.diff().loc[:end].iloc[-12 * years:]
    prof = d.groupby(d.index.month).mean()
    return prof - prof.mean()


def driver_frame(panel: pd.DataFrame, key: str) -> pd.DataFrame:
    """Features known at each month t (no look-ahead)."""
    cost = yoy(panel[f"cost_{key}" if f"cost_{key}" in panel else "agri_gbp"])
    f = {f"cost_l{lag}": cost.shift(lag) for lag in COST_LAGS}
    en = yoy(panel["energy_gbp"])
    f.update({f"energy_l{lag}": en.shift(lag) for lag in ENERGY_LAGS})
    fx = yoy(panel["usd_per_gbp"])
    f.update({f"fx_l{lag}": fx.shift(lag) for lag in FX_LAGS})
    f["awe"] = yoy(panel["awe"]).shift(AWE_LAG)
    return pd.DataFrame(f)


def own_frame(logp: pd.Series) -> pd.DataFrame:
    return pd.DataFrame({"own_yoy": 100 * logp.diff(12), "own_3m": 400 * logp.diff(3)})


def _ols(X: np.ndarray, y: np.ndarray, ridge: float = 1e-3) -> np.ndarray:
    Xc = np.column_stack([np.ones(len(X)), X])
    pen = ridge * len(y) * np.eye(Xc.shape[1])
    pen[0, 0] = 0
    return np.linalg.solve(Xc.T @ Xc + pen, Xc.T @ y)


def direct_forecast(panel: pd.DataFrame, key: str, origin: pd.Timestamp, H: int = 12, drivers: bool = True,
                    train_start: str = "2003-01-01") -> np.ndarray:
    """Forecast cumulative log change z_h for h = 1..H from `origin`, training only on data known at `origin`."""
    col = f"cpi_{key}"
    logp = 100 * np.log(panel[col].loc[:origin])
    prof = seasonal_profile(logp / 100, origin) * 100
    X = own_frame(logp / 100)
    if drivers:
        X = X.join(driver_frame(panel, key.replace("food_bev", "food")))
    X = X.loc[train_start:origin]
    mu, sd = X.mean(), X.std().replace(0, 1)
    Xs = ((X - mu) / sd)
    out = np.zeros(H)
    pv = prof.reindex(range(1, 13)).to_numpy()
    month0 = logp.index.month.to_numpy() - 1
    for h in range(1, H + 1):
        tgt = logp.shift(-h) - logp  # cumulative change t -> t+h
        # seasonal part of the change over the h target months (calendar months m+1 .. m+h)
        table = np.array([sum(pv[(m + j) % 12] for j in range(1, h + 1)) for m in range(12)])
        seas = pd.Series(table[month0], index=logp.index)
        y = (tgt - seas).loc[Xs.index]
        ok = y.notna() & Xs.notna().all(axis=1)
        ok &= y.index <= origin - pd.DateOffset(months=h)  # target realised by the origin
        beta = _ols(Xs[ok].to_numpy(), y[ok].to_numpy())
        x0 = Xs.loc[origin].fillna(0).to_numpy()
        out[h - 1] = beta[0] + x0 @ beta[1:] + seas.loc[origin]
    return out


def sarima_forecast(series: pd.Series, origin: pd.Timestamp, H: int = 12) -> np.ndarray:
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    y = 100 * np.log(series.loc["2003-01-01":origin])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = SARIMAX(y.to_numpy(), order=(1, 1, 0), seasonal_order=(0, 1, 1, 12)).fit(disp=False)
    return fit.forecast(H) - y.iloc[-1]


def to_yoy(series: pd.Series, origin: pd.Timestamp, z: np.ndarray) -> np.ndarray:
    """Cumulative change from the origin -> annual inflation rate at each target month."""
    logp = 100 * np.log(series.loc[:origin])
    H = len(z)
    base = np.array([logp.iloc[-1] - logp.iloc[-1 - (12 - h)] if h < 12 else 0.0 for h in range(1, H + 1)])
    return z + base


def forecast_all(panel: pd.DataFrame, key: str, origin: pd.Timestamp, H: int = 12) -> dict[str, np.ndarray]:
    """Annual inflation forecasts (yoy, %) for h = 1..H from every model."""
    s = panel[f"cpi_{key}"]
    cur = float(100 * np.log(s.loc[origin] / s.loc[origin - pd.DateOffset(months=12)]))
    z = {
        "ar": direct_forecast(panel, key, origin, H, drivers=False),
        "adl": direct_forecast(panel, key, origin, H, drivers=True),
        "sarima": sarima_forecast(s, origin, H),
    }
    out = {m: to_yoy(s, origin, v) for m, v in z.items()}
    out["rw"] = np.full(H, cur)
    out["ensemble"] = (out["sarima"] + out["adl"]) / 2
    return out


ALL_SERIES = list(CATEGORIES) + ["food", "food_bev"]
MODELS = ["rw", "ar", "sarima", "adl", "ensemble"]
