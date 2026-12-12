# %% [markdown]
# # 02 · Pass-through: how much of a cost shock reaches the shelf, and how fast?
#
# Two complementary tools:
# - **Local projections** (Jordà 2005): one regression per category and horizon. They give a flexible
#   cumulative response with no assumption about its shape. Commodities are measured in US$, so world-price and
#   exchange-rate shocks are separate.
# - **A VAR** (vector autoregression): global energy, food commodities and fertiliser, sterling and UK food CPI
#   together, with recursive (Cholesky) identification. World prices don't react to UK food prices within the month.

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ukgrocery import viz
from ukgrocery.config import CATEGORIES, RESULTS

viz.set_style()
lp = pd.read_csv(RESULTS / "lp_passthrough.csv")
summ = pd.read_csv(RESULTS / "lp_summary.csv")
names = {k: v[1] for k, v in CATEGORIES.items()} | {"food": "Food (all)"}

# %% [markdown]
# ## 1. Commodity pass-through by category
# β_h = % change in the category's CPI h months after a 1% rise in its commodity cost index (US$).

# %%
full = lp[(lp["sample"] == "2002-2026") & (lp.shock == "cost")]
fig, axes = plt.subplots(3, 4, figsize=(13, 8), sharex=True)
for ax, key in zip(axes.flat, list(CATEGORIES) + ["food"]):
    g = full[full.series == key]
    ax.fill_between(g.h, g.beta - 1.64 * g.se, g.beta + 1.64 * g.se, color=viz.LIGHT, alpha=0.5)
    ax.plot(g.h, g.beta, color=viz.DARK, lw=2)
    ax.axhline(0, color="black", lw=0.6)
    ax.set_title(names[key], fontsize=9)
for ax in axes[-1]:
    ax.set_xlabel("months after shock")
fig.suptitle("Cumulative pass-through of a 1% commodity cost shock (90% band)", fontweight="bold")
fig.tight_layout()
viz.save(fig, "02_lp_cost")

# %%
t = summ[(summ["sample"] == "2002-2026")].pivot(index="series", columns="shock", values="pt_12m")
t.index = [names[i] for i in t.index]
t.columns = [f"12-month pass-through: {c}" for c in t.columns]
t.sort_values(t.columns[1], ascending=False).round(3)

# %% [markdown]
# **Reading the table:**
# - **Oils & fats** passes on about 0.37% for every 1% move in vegetable-oil prices within a year: few processing steps
#   between the commodity and the shelf.
# - **Bread & cereals** passes on 0.18: wheat is a small share of a loaf's cost.
# - **Total food** passes on 0.40% for every 1% move in a broad food-commodity index.
# - **Sterling:** a 1% depreciation raises food prices by 0.25% within a year. The UK imports a large share of its food, and many inputs are priced in dollars.

# %% [markdown]
# ## 2. Did the 2021–23 surge change pass-through?

# %%
cmp = summ[summ.shock == "cost"].pivot(index="series", columns="sample", values="pt_12m")
cmp.index = [names[i] for i in cmp.index]
cmp["change"] = cmp["2002-2026"] - cmp["2002-2019"]
cmp.round(3)

# %% [markdown]
# Adding 2020–26 doesn't raise 12-month commodity pass-through, and lowers it for meat and oils & fats. The surge was
# **bigger shocks** passing through at roughly the usual rate (plus energy and wages), not retailers passing on more
# per pound of cost.

# %% [markdown]
# ## 3. VAR: impulse responses of UK food CPI

# %%
irf = pd.read_csv(RESULTS / "var_irf.csv")
labels = {"energy_usd": "energy +10%", "food_commodities_usd": "food commodities +10%",
          "fertiliser_usd": "fertiliser +10%", "gbp_depreciation": "sterling −10%"}
fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), sharey=True)
for ax, (s, lab) in zip(axes, labels.items()):
    g = irf[irf.shock == s]
    ax.fill_between(g.h, g.lo, g.hi, color=viz.LIGHT, alpha=0.5)
    ax.plot(g.h, g.response, color=viz.RED, lw=2)
    ax.axhline(0, color="black", lw=0.6)
    ax.set_title(lab, fontsize=10)
    ax.set_xlabel("months")
axes[0].set_ylabel("UK food CPI, cumulative %")
fig.suptitle("VAR: response of UK food prices to a 10% shock (90% Monte Carlo band)", fontweight="bold")
viz.save(fig, "02_var_irf")
irf[irf.h.isin([6, 12, 24])].round(2)

# %% [markdown]
# ## 4. How much of UK food inflation comes from abroad?
# Forecast-error variance decomposition: the share of the uncertainty in UK food CPI that each shock explains.

# %%
fevd = pd.read_csv(RESULTS / "var_fevd.csv", index_col=0)
fig, ax = plt.subplots(figsize=(9, 3.6))
bottom = np.zeros(len(fevd))
cols = [viz.RED, viz.ORANGE, viz.GREEN, viz.BLUE, viz.GREY]
for c, colr in zip(fevd.columns, cols):
    ax.bar(fevd.index, 100 * fevd[c], bottom=bottom, color=colr, label=c.replace("_", " "))
    bottom += 100 * fevd[c].to_numpy()
ax.set_xlabel("forecast horizon (months)")
ax.set_ylabel("% of forecast-error variance")
ax.set_title("Share of UK food CPI uncertainty explained by each shock")
ax.legend(ncol=5, fontsize=7, loc="lower center", bbox_to_anchor=(0.5, -0.32))
viz.save(fig, "02_fevd")
(100 * fevd.loc[[6, 12, 24]]).round(1)
