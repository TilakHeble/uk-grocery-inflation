# 03 · Local projections and pass-through

## 1. The question
"If wheat prices rise 10%, how much do bread prices rise, and over how long?" The answer is a **cumulative impulse
response**: the path of prices after a shock, with everything else held as it typically moves.

## 2. Local projections (Jordà, 2005)
Estimate one regression **for each horizon h**:

    100·(log P_{t+h} − log P_{t−1}) = a_h + β_h·shock_t + controls_t + ε_{t+h}

β_h is the cumulative response at horizon h. The controls are 12 lags of price changes and of every shock, plus month dummies.
Compared with deriving responses from a VAR (lesson 04), LPs:
- impose no shape on the response (each horizon is estimated separately)
- are robust to misspecifying the dynamics
- cost some precision, giving wider bands.

## 3. Honest standard errors
The h-step errors ε_{t+h} overlap across consecutive t, so they are autocorrelated by construction. Use
**Newey–West (HAC)** standard errors with at least h lags (`cov_type="HAC"` in statsmodels).

## 4. Separate the channels
If commodity costs are measured in pounds, a sterling depreciation already shows up in them, and the
exchange-rate coefficient becomes uninterpretable. This repo measures commodities in **US dollars** and enters
sterling depreciation as its own shock, so each coefficient has a clear meaning.

```python
import pandas as pd
from ukgrocery.passthrough import local_projection
panel = pd.read_csv("data/processed/monthly_panel.csv", index_col=0, parse_dates=True)
lp = local_projection(panel, "oils_fats", h_max=12)
print(lp[lp.h.isin([0, 3, 6, 12])].pivot(index="h", columns="shock", values="beta").round(3))
```

A cost elasticity of about 0.37 after 12 months means a 10% rise in vegetable-oil prices raises the CPI for oils & fats by
about 3.7% within a year.

## 5. Regime comparison
Re-estimating on 2002–2019 alone shows whether the 2021–23 surge changed pass-through. In this data the 12-month commodity
pass-through for total food is essentially unchanged (0.40 in both samples). The surge was big shocks passing through
at the usual rate, not retailers passing through more per pound.
