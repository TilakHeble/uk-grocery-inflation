# 02 · Forecasting with drivers: the ADL model

## 1. Autoregressive distributed lag (ADL)
An ADL(p, q) regresses a variable on its own lags and lags of explanatory variables:

    π_t = α + Σ φᵢ π_{t−i} + Σ βⱼ x_{t−j} + ε_t

Here π is a category's inflation and x the annual change in its commodity cost index (in £), energy, the exchange rate and wages.
The β's show *when* costs matter. Notebook 01 found correlations peaking 6–12 months after the cost change.

## 2. Direct multi-step forecasting with drivers
To forecast h months ahead, the usual problem is that you'd also need forecasts of the drivers. **Direct**
forecasting avoids that: for each h, regress the outcome at t+h on information at t:

    100·log(P_{t+h}/P_t) − seasonal_h = a_h + b_h′·features_t + e

One regression per horizon, no driver forecasts needed, no error compounding. `src/ukgrocery/models.py::direct_forecast`.

## 3. Real-time discipline: no look-ahead
Three traps:
1. **Training rows whose target hasn't happened yet.** At origin t, a row from t−3 with h = 6 has its target at t+3: still in the future.
   Only rows with origin + h ≤ t are used.
2. **Publication lags.** Earnings for month t are published about 6 weeks later, so the model uses earnings lagged 2 months.
3. **Standardising with future data.** Means and standard deviations come from the training window only.

The test suite checks this directly: multiplying every value *after* the origin by 3 must leave the forecast unchanged.

```python
import numpy as np, pandas as pd
from ukgrocery.models import direct_forecast
panel = pd.read_csv("data/processed/monthly_panel.csv", index_col=0, parse_dates=True)
origin = pd.Timestamp("2021-09-01")
base = direct_forecast(panel, "food", origin)
tampered = panel.copy(); tampered.loc[tampered.index > origin, ["cpi_food", "agri_gbp", "energy_gbp"]] *= 3
print("forecast unchanged after tampering with the future:", np.allclose(base, direct_forecast(tampered, "food", origin)))
```

## 4. Seasonality inside a direct model
Monthly price changes are seasonal (January sales, summer fruit). The model subtracts the expected seasonal part of
the change over the h target months, estimated from the last 8 years up to the origin, and adds it back.

## 5. When drivers help and when they don't
In the backtest the ADL is the single best model for sugar & confectionery and other food, close to the best for total
food, and by far the best during the 2021–23 surge. For fruit it is worse than "no change": bananas and oranges are poor proxies for what UK households
buy, so the driver adds noise. **Drivers help only when they are genuinely upstream of the price.**

```python
s = pd.read_csv("results/backtest_summary.csv")
print(s[s.model == "adl"].set_index("series").rel_RMSE_vs_rw.sort_values().round(2).to_string())
```
