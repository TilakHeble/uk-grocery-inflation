# %% [markdown]
# # 01 · UK food prices and what drives them
#
# **Question:** what does each of the 11 CPI food and soft-drink categories respond to, and with what delay?
#
# **Sources:**
# - ONS consumer price indices (MM23): class indices and annual weights
# - World Bank commodity prices (the "Pink Sheet")
# - Bank of England US$/£ monthly average
# - ONS average weekly earnings (KAB9)
#
# Every commodity price is converted to sterling, because that is what UK importers and manufacturers pay.

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ukgrocery import viz
from ukgrocery.config import CATEGORIES, PANEL, WEIGHTS

viz.set_style()
panel = pd.read_csv(PANEL, index_col=0, parse_dates=True)
weights = pd.read_csv(WEIGHTS, index_col=0)
last = panel["cpi_food"].last_valid_index()
print(f"CPI {panel.index.min():%b %Y} – {last:%b %Y}; commodities to {panel['agri_gbp'].last_valid_index():%b %Y}")

# %% [markdown]
# ## 1. The categories and their weights
# Weights are parts per 1,000 of the whole CPI basket. Food and soft drinks are about a tenth of household spending.

# %%
w = weights.loc[[2019, 2023, 2025, 2026], list(CATEGORIES)].T
w.index = [CATEGORIES[k][1] for k in w.index]
w["drivers"] = [", ".join(CATEGORIES[k][2]) for k in CATEGORIES]
w.round(2)

# %% [markdown]
# The 2026 weights changed more than usual (bread and cereals fell from 19.6 to 18.0 parts per 1,000). 2026 is also when ONS brought
# **grocery scanner data** (supermarket checkout records) into the CPI in March. Notebook 03 checks whether the switch
# left a visible break in the monthly changes.

# %% [markdown]
# ## 2. Twenty years of food inflation by category

# %%
yoy = pd.DataFrame({CATEGORIES[k][1]: 100 * np.log(panel[f"cpi_{k}"]).diff(12) for k in CATEGORIES}).loc["2006":last]
annual = yoy.groupby(yoy.index.year).mean().T
fig, ax = plt.subplots(figsize=(11, 4.6))
im = ax.imshow(annual.values, cmap="RdBu_r", vmin=-15, vmax=15, aspect="auto")
ax.set_yticks(range(len(annual)), annual.index)
ax.set_xticks(range(0, annual.shape[1], 2), annual.columns[::2])
ax.grid(False)
fig.colorbar(im, ax=ax, label="average annual inflation (%)")
ax.set_title("Annual food inflation by CPI category: 2022–23 stands out in every row")
viz.save(fig, "01_inflation_heatmap")

# %%
print("Peak annual inflation 2022–23 by category:")
print(yoy.loc["2022":"2023"].max().sort_values(ascending=False).round(1).to_string())

# %% [markdown]
# ## 3. Cost indices: each category's commodity drivers in sterling
# A category's cost index is the geometric mean of its drivers, each rebased to 2015 = 100.

# %%
fig, ax = plt.subplots()
for col, lab, c in [("agri_gbp", "food commodities (£)", viz.ORANGE), ("energy_gbp", "energy: gas + oil (£)", viz.RED),
                    ("fert_gbp", "fertiliser (£)", viz.GREEN)]:
    ax.plot(panel.index, panel[col], label=lab, color=c, lw=1.8)
ax2 = ax.twinx()
ax2.plot(panel.index, panel["cpi_food"], color=viz.DARK, lw=2.4, label="UK food CPI (right)")
ax2.grid(False)
ax2.spines["right"].set_visible(True)
ax.set_yscale("log")
ax.set_ylabel("index, 2015 = 100 (log)")
ax2.set_ylabel("CPI food, 2015 = 100")
ax.set_title("World prices in sterling, and UK food prices")
fig.legend(loc="upper left", bbox_to_anchor=(0.08, 0.92), fontsize=8)
viz.save(fig, "01_drivers")

# %% [markdown]
# ## 4. Lead and lag: costs move first
# Correlation between each category's annual inflation and its cost index's annual change *L months earlier*.

# %%
def yo(s):
    return 100 * np.log(s).diff(12)


lags = range(0, 19, 3)
lead = pd.DataFrame({CATEGORIES[k][1]: [yo(panel[f"cpi_{k}"]).corr(yo(panel[f"cost_{k}"]).shift(L)) for L in lags]
                     for k in CATEGORIES}, index=list(lags)).T
fig, ax = plt.subplots(figsize=(9, 4.4))
im = ax.imshow(lead.values, cmap="Greens", vmin=0, vmax=0.7, aspect="auto")
ax.set_yticks(range(len(lead)), lead.index)
ax.set_xticks(range(len(lead.columns)), [f"{L}m" for L in lead.columns])
for i in range(lead.shape[0]):
    for j in range(lead.shape[1]):
        ax.text(j, i, f"{lead.values[i, j]:.2f}", ha="center", va="center", fontsize=7)
ax.grid(False)
ax.set_xlabel("cost index leads CPI by")
ax.set_title("Commodity costs lead shelf prices by 6–12 months")
viz.save(fig, "01_lead_lag")
lead.idxmax(axis=1).rename("lag with highest correlation (months)")

# %% [markdown]
# For most categories the correlation peaks 6–12 months after the cost change, so commodity prices *today* carry
# information about shelf prices next year. That is the signal the ADL model and the pass-through analysis exploit.
# Fruit and soft drinks have weak links: bananas and oranges are a small part of UK fruit spending, and soft drinks
# are mostly packaging, sugar tax and brand pricing.

# %% [markdown]
# ## 5. Where the drivers are now

# %%
now = pd.DataFrame({"annual change to latest month (%)": [yo(panel[c]).dropna().iloc[-1] for c in
                    ["energy_gbp", "agri_gbp", "fert_gbp", "usd_per_gbp"]]},
                   index=["energy (£)", "food commodities (£)", "fertiliser (£)", "US$ per £"])
now.round(1)
