# 01 · Inflation arithmetic

## 1. Index, monthly rate, annual rate
A price index P_t (2015 = 100) is the cost of a fixed basket relative to the base year.

| Rate | Exact | Log version (used in this repo) |
|---|---|---|
| monthly | P_t / P_{t−1} − 1 | 100·Δlog P_t |
| annual ("12-month") | P_t / P_{t−12} − 1 | 100·(log P_t − log P_{t−12}) |

Log changes **add up**: the annual log change is the sum of the 12 monthly log changes. That is why the models
forecast the cumulative log change from the origin and then convert it:

    annual rate at t+h = [log P_{t+h} − log P_t] + [log P_t − log P_{t+h−12}]
                          (to forecast)            (already known if h < 12)

For small rates the two versions are almost identical; at 18% they differ by about 1.5 points (log 1.18 = 16.6%).

```python
import numpy as np, pandas as pd
p = pd.read_csv("data/processed/monthly_panel.csv", index_col=0, parse_dates=True)["cpi_food"].dropna()
exact = 100 * (p / p.shift(12) - 1)
logr = 100 * np.log(p).diff(12)
print(pd.DataFrame({"exact %": exact, "log %": logr}).loc[["2019-06-01", "2023-03-01", "2026-09-01"]].round(2))
```

## 2. Base effects
The annual rate compares with the same month a year ago, so it can fall even while prices keep rising. When a big
monthly jump drops out of the 12-month window, the annual rate falls mechanically. Food inflation fell from 19.6%
(March 2023) to 1.3% (August 2024) partly because the huge 2022 monthly rises dropped out, not because prices fell.

```python
m = 100 * np.log(p).diff()
print("monthly food price changes, 2022 vs 2024 (average %):", round(m.loc["2022"].mean(), 2), round(m.loc["2024"].mean(), 2))
```

## 3. Weights and aggregation
ONS weights each class by its share of household spending (parts per 1,000 of the CPI basket), updated every year.
The aggregate is **chain-linked**: each year's index is built with that year's weights and linked to the previous
year in January. To a good approximation, aggregate annual inflation ≈ Σ wᵢ·πᵢ / Σ wᵢ.

```python
from ukgrocery.config import CATEGORIES
w = pd.read_csv("data/processed/cpi_weights.csv", index_col=0)
panel = pd.read_csv("data/processed/monthly_panel.csv", index_col=0, parse_dates=True)
food_cls = [k for k, v in CATEGORIES.items() if v[0].startswith("01.1.")]
yoy = {k: 100 * np.log(panel[f"cpi_{k}"]).diff(12) for k in food_cls + ["food"]}
approx = sum(w.loc[d.year, k] * yoy[k].loc[d] for k in food_cls for d in [pd.Timestamp("2023-03-01")]) / w.loc[2023, food_cls].sum()
print(f"Mar 2023 food inflation: official {yoy['food'].loc['2023-03-01']:.2f}%, weighted classes {approx:.2f}%")
```

The approximation is close but not exact, because of chain-linking and because the 12-month window spans two weight years.
That is one reason a direct forecast of the aggregate can beat adding up the parts (lesson 05).
