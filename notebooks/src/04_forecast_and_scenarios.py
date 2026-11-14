# %% [markdown]
# # 04 · The forecast, its uncertainty, and what could change it
#
# Ensemble forecasts from the latest CPI month, with conformal prediction intervals built from the model's own
# backtest errors, and five scenario presets driven by the local-projection pass-through estimates.

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ukgrocery import viz
from ukgrocery.config import CATEGORIES, RESULTS

viz.set_style()
fc = pd.read_csv(RESULTS / "forecast.csv", parse_dates=["month", "origin"])
hist = pd.read_csv(RESULTS / "history.csv", parse_dates=["month"])
origin = fc.origin.iloc[0]
print(f"forecast origin: {origin:%B %Y}")

# %% [markdown]
# ## 1. Total food

# %%
f = fc[fc.series == "food"]
h = hist[(hist.series == "food") & (hist.month >= "2019-01-01")]
fig, ax = plt.subplots()
ax.plot(h.month, h.actual, color="black", lw=2, label="actual")
ax.fill_between(f.month, f.lo95, f.hi95, color=viz.LIGHT, alpha=0.35, label="95%")
ax.fill_between(f.month, f.lo80, f.hi80, color=viz.BLUE, alpha=0.3, label="80%")
ax.plot(f.month, f.forecast, color=viz.RED, lw=2.2, ls="--", label="ensemble forecast")
ax.plot(f.month, f.adl, color=viz.ORANGE, lw=1, ls=":", label="ADL (drivers)")
ax.plot(f.month, f.sarima, color=viz.BLUE, lw=1, ls=":", label="SARIMA")
ax.axhline(0, color="black", lw=0.5)
ax.set_ylabel("annual food inflation (%)")
ax.set_title(f"UK food inflation: forecast from {origin:%b %Y}")
ax.legend(ncol=3, fontsize=8)
viz.save(fig, "04_food_forecast")
f.set_index("month")[["forecast", "lo80", "hi80", "lo95", "hi95", "rw", "sarima", "adl"]].round(1)

# %% [markdown]
# Food inflation was 1.2% in September 2026. The ensemble expects it to rise to about 5% by September 2027:
# - **Energy:** in sterling, energy prices are up about 70% on the year.
# - **Commodities:** grain costs are up about 29% and food commodities about 8%.
#
# The ADL, which reads these drivers directly, is the most bullish (about 6.4%). SARIMA, which sees only the price history,
# expects about 3.6%. The 95% range is wide and skewed upwards, because the backtest errors that define it include 2022.

# %% [markdown]
# ## 2. By category, 12 months ahead

# %%
c12 = fc[(fc.h == 12) & fc.series.isin(CATEGORIES)].sort_values("forecast")
now = hist[hist.month == origin].set_index("series").actual
fig, ax = plt.subplots(figsize=(9, 4.6))
y = np.arange(len(c12))
ax.hlines(y, c12.lo80, c12.hi80, color=viz.LIGHT, lw=6, label="80% interval")
ax.scatter(c12.forecast, y, color=viz.RED, zorder=3, label=f"forecast {c12.month.iloc[0]:%b %Y}")
ax.scatter(now.reindex(c12.series), y, color="black", marker="|", s=200, zorder=3, label=f"now ({origin:%b %Y})")
ax.set_yticks(y, c12.label)
ax.axvline(0, color="black", lw=0.5)
ax.set_xlabel("annual inflation (%)")
ax.set_title("Annual inflation by category: now and in 12 months")
ax.legend(fontsize=8, loc="lower right")
viz.save(fig, "04_categories")

# %% [markdown]
# ## 3. Interval coverage (online test)

# %%
cov = pd.read_csv(RESULTS / "interval_coverage.csv", index_col=[0, 1])
cov

# %% [markdown]
# The intervals use only errors already observed at each origin.
# - **Outside the surge:** they cover 79% and 90% of outcomes against nominal 80% and 95%, close to target.
# - **During the 2021–23 surge:** they covered only 44%. Intervals built from past errors can't anticipate a regime the
#   past didn't contain. The scenarios below exist to explore that kind of risk.

# %% [markdown]
# ## 4. Scenarios

# %%
sc = pd.read_csv(RESULTS / "scenarios.csv", parse_dates=["month"])
food = sc[sc.series == "food"]
fig, ax = plt.subplots()
base = food[food.scenario == food.scenario.iloc[0]]
ax.plot(base.month, base.baseline, color="black", lw=2.2, label="baseline")
for (name, g), c in zip(food.groupby("scenario", sort=False), [viz.GREEN, viz.RED, viz.BLUE, viz.ORANGE, viz.DARK]):
    ax.plot(g.month, g.scenario_forecast, color=c, lw=1.5, ls="--", label=name)
ax.set_ylabel("annual food inflation (%)")
ax.set_title("Food inflation under each scenario (shock applied in the first forecast month)")
ax.legend(fontsize=7)
viz.save(fig, "04_scenarios")
tab = sc[sc.h == 12].pivot(index="series", columns="scenario", values="delta")
tab.index = [CATEGORIES[k][1] if k in CATEGORIES else k for k in tab.index]
tab.round(2)

# %% [markdown]
# Scenario effects after 12 months, total food:
# - **Fertiliser +31%** (the World Bank's 2026 projection): +0.25 percentage points. It works mainly through vegetables, and
#   the VAR shows little direct effect on food prices.
# - **Energy +25%:** about +1.7 percentage points.
# - **Sterling −10%:** about +1.4 percentage points.
# - **Combined Middle East shock:** about +2.4 percentage points, taking food inflation to roughly 7.4%.
