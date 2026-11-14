# 05 · Evaluating forecasts across regimes

## 1. Relative RMSE
RMSE in percentage points is easy to read but depends on how volatile a category is. Divide by the RMSE of a
benchmark ("no change": annual inflation stays where it is) to compare across categories. Below 1 beats the benchmark.

## 2. Is the difference significant? Diebold–Mariano
With loss differential d_t = e²_{A,t} − e²_{B,t}, the DM statistic is mean(d) / s.e.(mean d), where the standard error is
HAC because h-step errors overlap. Under the null of equal accuracy it is approximately standard normal.

```python
import numpy as np, pandas as pd
bt = pd.read_parquet("results/backtest.parquet") if __import__("pathlib").Path("results/backtest.parquet").exists() else None
s = pd.read_csv("results/backtest_summary.csv").set_index(["series", "model"])
print("RMSE during the 2021–23 surge (food):", s.loc["food"]["RMSE_2021-23 surge"].round(2).to_dict())
if bt is not None:
    import statsmodels.api as sm
    g = bt[(bt.series == "food") & (bt.h == 12)].dropna(subset=["actual"])
    e = g.pivot(index="origin", columns="model", values="forecast").sub(g.groupby("origin").actual.first(), axis=0)
    d = e["rw"] ** 2 - e["ensemble"] ** 2
    fit = sm.OLS(d.to_numpy(), np.ones(len(d))).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
    print(f"DM statistic (ensemble vs no-change, food, h=12): {fit.tvalues[0]:.2f}")
```

With 66 quarterly origins and heavy overlap at 12 months, even a sizeable RMSE gain can fall short of significance.
That is a reason to report several horizons and the surge period separately.

## 3. Average accuracy hides the episode that matters
Across all origins the ensemble beats "no change" by about 28% for total food. During the 2021–23 surge the
driver model (ADL) had a 3.5-point RMSE, against 5.8 for "no change" and 6.2 for SARIMA. A model chosen only on calm periods could look fine
and fail exactly when forecasts are needed most.

## 4. Intervals in a new regime
Conformal intervals built from past errors cover 79% and 90% outside the surge (nominal 80% and 95%), but only 44%
during it. Intervals can only reflect the kinds of error already seen. For risks outside that range, use scenarios
(lesson 06).

## 5. Direct or bottom-up aggregates
For total food, a direct forecast (relative RMSE 0.72) beat weighting the 11 category forecasts (0.77). Category
errors accumulate, and the aggregate's driver is cleaner. In project 6a the hierarchy rewarded reconciliation instead.
Which approach wins depends on the data, so test both.
