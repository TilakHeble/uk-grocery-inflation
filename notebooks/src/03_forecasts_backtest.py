# %% [markdown]
# # 03 · Forecasting each category: what beats "no change"?
#
# Rolling-origin backtest: 66 quarterly origins (March 2010 – June 2026). Each forecasts annual inflation 1–12
# months ahead for 11 categories and 2 aggregates, using only data available at that origin.
#
# | model | idea |
# |---|---|
# | `rw` | annual inflation stays where it is (the benchmark) |
# | `ar` | direct regression on the category's own recent inflation and seasonal pattern |
# | `sarima` | ARIMA(1,1,0)(0,1,1)₁₂ on the log index |
# | `adl` | `ar` + lagged sterling commodity costs, energy, exchange rate, wages |
# | `ensemble` | average of `sarima` and `adl` |

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ukgrocery import viz
from ukgrocery.config import CATEGORIES, PANEL, RESULTS

viz.set_style()
summ = pd.read_csv(RESULTS / "backtest_summary.csv")
bt = pd.read_parquet(RESULTS / "backtest.parquet")
names = {k: v[1] for k, v in CATEGORIES.items()} | {"food": "Food (direct)", "food_bu": "Food (bottom-up)",
                                                    "food_bev": "Food & bev (direct)", "food_bev_bu": "Food & bev (bottom-up)"}
print(f"{bt.origin.nunique()} origins, {len(bt.dropna(subset=['actual'])):,} scored forecasts")

# %% [markdown]
# ## 1. Relative RMSE vs "no change" (below 1 = better), all horizons

# %%
order = list(CATEGORIES) + ["food", "food_bu", "food_bev", "food_bev_bu"]
models = ["ar", "sarima", "adl", "ensemble"]
rel = summ.pivot(index="series", columns="model", values="rel_RMSE_vs_rw").loc[order, models]
fig, ax = plt.subplots(figsize=(7, 7))
im = ax.imshow(rel.values, cmap="RdYlGn_r", vmin=0.6, vmax=1.2, aspect="auto")
ax.set_xticks(range(len(models)), models)
ax.set_yticks(range(len(order)), [names[i] for i in order])
for i in range(rel.shape[0]):
    for j in range(rel.shape[1]):
        ax.text(j, i, f"{rel.values[i, j]:.2f}", ha="center", va="center", fontsize=8)
ax.grid(False)
fig.colorbar(im, ax=ax, shrink=0.6, label="RMSE / RMSE of no-change")
ax.set_title("Backtest accuracy relative to 'no change'")
viz.save(fig, "03_rel_rmse")
rel.round(2)

# %% [markdown]
# ## 2. The test that matters: the 2021–23 surge

# %%
surge = summ.pivot(index="series", columns="model", values="RMSE_2021-23 surge").loc[order, ["rw"] + models]
surge.round(2)

# %%
panel = pd.read_csv(PANEL, index_col=0, parse_dates=True)
act = 100 * np.log(panel["cpi_food"]).diff(12)
fig, ax = plt.subplots()
ax.plot(act.loc["2020-06":"2024-06"], color="black", lw=2.4, label="actual food inflation")
for o, ls in [("2021-09-01", "-"), ("2022-06-01", "--")]:
    g = bt[(bt.series == "food") & (bt.origin == o)]
    for m in ["rw", "sarima", "adl"]:
        gm = g[g.model == m]
        ax.plot(gm.target, gm.forecast, ls=ls, color=viz.MODEL_COLOURS[m], lw=1.6,
                label=f"{m} from {pd.Timestamp(o):%b %Y}" if True else None)
ax.set_ylabel("annual food inflation (%)")
ax.set_title("Only the driver model saw the 2022 surge coming")
ax.legend(ncol=2, fontsize=7)
viz.save(fig, "03_surge")

# %% [markdown]
# From September 2021, when food inflation was 1%:
# - "No change" and SARIMA both forecast about 1% a year later.
# - The ADL, reading the commodity and energy shock already in the data, forecast about 6%.
# - The outcome was 13.7%.
#
# No model caught the full size of the surge, but only the driver model pointed the right way.
# Over the whole surge window, ADL error for food was 3.5 percentage points, against 5.8 for "no change" and 6.2 for SARIMA.

# %% [markdown]
# ## 3. Direct vs bottom-up aggregates
# For total food, forecasting the aggregate directly beats weighting the 11 category forecasts. The opposite of
# project 6a's A&E hierarchy: here the aggregate's driver (a broad food-commodity index) is cleaner than many noisy
# category-level relationships, and weighting accumulates their errors.

# %%
summ[summ.series.isin(["food", "food_bu", "food_bev", "food_bev_bu"]) & summ.model.isin(["ensemble", "adl"])][
    ["series", "model", "RMSE", "rel_RMSE_vs_rw"]].round(3)

# %% [markdown]
# ## 4. Accuracy by horizon (total food)

# %%
hz = pd.read_csv(RESULTS / "backtest_by_horizon.csv")
fig, ax = plt.subplots(figsize=(8, 3.6))
for m in ["rw", "ar", "sarima", "adl", "ensemble"]:
    g = hz[(hz.series == "food") & (hz.model == m)]
    ax.plot(g.h, g.RMSE, marker="o", ms=3, color=viz.MODEL_COLOURS[m], label=m, lw=2.2 if m == "ensemble" else 1.3)
ax.set_xlabel("months ahead")
ax.set_ylabel("RMSE (percentage points)")
ax.set_title("Food inflation forecast error by horizon")
ax.legend(ncol=5)
viz.save(fig, "03_horizon")

# %% [markdown]
# ## 5. Did the March 2026 switch to scanner data leave a break?
# Compare each category's March 2026 monthly change with its March average 2015–2025, in standard deviations.

# %%
m = 100 * np.log(panel[[f"cpi_{k}" for k in CATEGORIES]]).diff()
mar = m[m.index.month == 3]
z = (mar.loc["2026-03-01"] - mar.loc["2015":"2025"].mean()) / mar.loc["2015":"2025"].std()
z.index = [names[k] for k in CATEGORIES]
z.round(2).sort_values()

# %% [markdown]
# No category moved by more than 1.5 standard deviations from its usual March change, so there is no visible level
# break at the switch. Changes in seasonal patterns may only show up over several years; the model's errors after March 2026
# are worth monitoring.
