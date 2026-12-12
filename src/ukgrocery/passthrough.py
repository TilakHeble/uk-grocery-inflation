"""How much of a cost shock reaches the shelf, and how fast?

1. Local projections (Jordà 2005), one regression per class and horizon h = 0..24:

     100·(log P_{t+h} − log P_{t−1}) = a_h + β_h·Δc_t + γ_h·Δe_t + φ_h·Δd_t
                                       + Σ_{l=1..12} (lags of Δp, Δc, Δe, Δd) + month dummies + ε

   Δc = monthly % change in the class's commodity cost index (US$), Δe = energy (gas + Brent, US$),
   Δd = sterling depreciation against the dollar (−Δ log US$/£). Measuring commodities in dollars keeps the
   world-price and exchange-rate channels separate. β_h is the cumulative % change in shelf
   prices h months after a 1% cost shock: the *pass-through elasticity*. Newey-West standard errors.
   Estimated on the full sample and on 2002–2019 to see whether the 2021–23 surge changed pass-through.

2. A VAR on global energy and food-commodity prices (US$), sterling depreciation and UK food CPI, with
   recursive (Cholesky) identification in that order: world prices don't respond to UK food prices
   within the month. Cumulative impulse responses and forecast-error variance decompositions.
"""
from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm

from .backtest import load_panel
from .config import CATEGORIES, RESULTS

H_MAX = 24
LAGS = 12
VAR_LAGS = 12


def _dlog(s: pd.Series) -> pd.Series:
    return 100 * np.log(s).diff()


def local_projection(panel: pd.DataFrame, key: str, end: str | None = None, h_max: int = H_MAX) -> pd.DataFrame:
    p = panel.loc[:end] if end else panel
    p = p.loc[: p[f"cpi_{key}"].last_valid_index()]
    logp = 100 * np.log(p[f"cpi_{key}"])
    cost_col = f"cost_{key}" if f"cost_{key}" in p else "agri_gbp"
    usd = p["usd_per_gbp"]
    # commodity costs in US$, so the exchange-rate channel is measured separately by `depreciation`
    shocks = pd.DataFrame({"cost": _dlog(p[cost_col] * usd), "energy": _dlog(p["energy_gbp"] * usd),
                           "depreciation": -_dlog(usd)})
    dp = logp.diff()
    ctrl = {f"dp_l{lag}": dp.shift(lag) for lag in range(1, LAGS + 1)}
    for c in shocks:
        ctrl.update({f"{c}_l{lag}": shocks[c].shift(lag) for lag in range(1, LAGS + 1)})
    month = pd.get_dummies(p.index.month, prefix="m", drop_first=True, dtype=float).set_index(p.index)
    base = pd.concat([shocks, pd.DataFrame(ctrl), month], axis=1)
    rows = []
    for h in range(h_max + 1):
        y = logp.shift(-h) - logp.shift(1)
        d = pd.concat([y.rename("y"), base], axis=1).dropna()
        X = sm.add_constant(d.drop(columns="y"))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = sm.OLS(d["y"], X).fit(cov_type="HAC", cov_kwds={"maxlags": h + 1})
        for s in shocks:
            rows.append({"series": key, "shock": s, "h": h, "beta": fit.params[s], "se": fit.bse[s], "n": int(fit.nobs)})
    return pd.DataFrame(rows)


def summarise_lp(lp: pd.DataFrame) -> pd.DataFrame:
    """Pass-through after 6, 12 and 24 months, the peak, and the months to reach half of the 24-month effect."""
    out = []
    for (series, shock, sample), g in lp.groupby(["series", "shock", "sample"]):
        g = g.set_index("h").beta
        full = g.loc[H_MAX]
        half = next((h for h, v in g.items() if full > 0 and v >= full / 2), np.nan)
        out.append({"series": series, "shock": shock, "sample": sample, "pt_6m": g.loc[6], "pt_12m": g.loc[12],
                    "pt_24m": full, "peak": g.max(), "months_to_half": half})
    return pd.DataFrame(out)


def var_analysis(panel: pd.DataFrame, end: str | None = None, steps: int = 24):
    from statsmodels.tsa.api import VAR

    p = panel.loc[: panel["cpi_food"].last_valid_index()]
    if end:
        p = p.loc[:end]
    usd = p["usd_per_gbp"]
    data = pd.DataFrame({
        "energy_usd": _dlog(p["energy_gbp"] * usd),
        "food_commodities_usd": _dlog(p["agri_gbp"] * usd),
        "fertiliser_usd": _dlog(p["fert_gbp"] * usd),
        "gbp_depreciation": -_dlog(usd),
        "uk_food_cpi": _dlog(p["cpi_food"]),
    }).dropna()
    month = pd.get_dummies(data.index.month, prefix="m", drop_first=True, dtype=float).set_index(data.index)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = VAR(data, exog=month)
        # information criteria pick 1 lag, which cannot represent a pass-through that builds over 6–12
        # months (see the local projections); 12 lags = one year of dynamics
        lag = VAR_LAGS
        res = model.fit(lag)
        irf = res.irf(steps)
        cum = irf.orth_cum_effects  # (steps+1, n, n): response of i to shock j
        lo, hi = irf.cum_errband_mc(orth=True, repl=500, signif=0.1, seed=0)
    names = list(data.columns)
    j_food = names.index("uk_food_cpi")
    rows = []
    for j, shock in enumerate(names[:-1]):
        impact = irf.orth_irfs[0, j, j]  # size of a 1-s.d. shock in its own units (%)
        scale = 10 / impact  # express as a 10% shock
        for h in range(steps + 1):
            rows.append({"shock": shock, "h": h, "response": cum[h, j_food, j] * scale,
                         "lo": lo[h, j_food, j] * scale, "hi": hi[h, j_food, j] * scale})
    fevd = res.fevd(steps).decomp[j_food]  # (steps, n)
    fe = pd.DataFrame(fevd, columns=names)
    fe.index = np.arange(1, steps + 1)
    return pd.DataFrame(rows), fe, lag


def main():
    panel = load_panel()
    frames = []
    for key in list(CATEGORIES) + ["food"]:
        for sample, end in [("2002-2026", None), ("2002-2019", "2019-12-01")]:
            frames.append(local_projection(panel, key, end).assign(sample=sample))
    lp = pd.concat(frames, ignore_index=True)
    lp.to_csv(RESULTS / "lp_passthrough.csv", index=False)
    s = summarise_lp(lp)
    s.to_csv(RESULTS / "lp_summary.csv", index=False)
    irf, fevd, lag = var_analysis(panel)
    irf.to_csv(RESULTS / "var_irf.csv", index=False)
    fevd.to_csv(RESULTS / "var_fevd.csv", index_label="h")
    print(s[(s["shock"] == "cost")].pivot(index="series", columns="sample", values="pt_12m").round(3))
    print(s[(s["shock"] == "energy")].pivot(index="series", columns="sample", values="pt_12m").round(3))
    print(s[(s["shock"] == "depreciation")].pivot(index="series", columns="sample", values="pt_12m").round(3))
    print("VAR lag", lag)
    print(irf[irf.h.isin([6, 12, 24])].round(2).to_string(index=False))
    print(fevd.loc[[12, 24]].round(3))


if __name__ == "__main__":  # pragma: no cover
    main()
