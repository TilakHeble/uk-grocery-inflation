# 04 · VARs, identification and impulse responses

## 1. Vector autoregression
A VAR(p) models several variables together, each depending on p lags of all of them:

    y_t = c + A_1 y_{t−1} + … + A_p y_{t−p} + u_t

Here y = [energy, food commodities, fertiliser (all US$), sterling depreciation, UK food CPI], monthly % changes, with
month dummies as exogenous terms.

## 2. Identification
The reduced-form errors u_t are correlated, so "a shock to energy" isn't defined until we say how contemporaneous
correlation is split. **Recursive (Cholesky) identification** orders the variables so that each can respond within the month only
to those before it. Ordering world prices first, then sterling, then UK food CPI encodes a plausible assumption: UK grocery prices don't move
world commodity markets or the exchange rate within a month.

## 3. Lag length
Information criteria (AIC, BIC) chose 1 lag here. But pass-through builds over 6–12 months (lesson 03), so a 1-lag VAR
can't represent it: its impulse responses go flat after one month. The repo uses 12 lags, one year of dynamics, and
says why. Statistical criteria are a guide, not a rule.

## 4. Reading the output
- **Cumulative impulse response:** the % change in food CPI after a 10% shock. Here food commodities +10% gives about +3%
  after 12 months and +5% after 24 months.
- **Forecast-error variance decomposition (FEVD):** the share of food CPI's forecast uncertainty due to each shock. After 2 years
  about 40% comes from world prices and sterling.

```python
import pandas as pd
irf = pd.read_csv("results/var_irf.csv")
print(irf[irf.h.isin([12, 24])].round(2).to_string(index=False))
fevd = pd.read_csv("results/var_fevd.csv", index_col=0)
print((100 * fevd.loc[[12, 24]]).round(1))
```

## 5. VAR or local projections?
Both estimate impulse responses. The VAR is more efficient if its dynamics are right; LPs are more robust if they're
not. Agreement between them is reassuring. Here the VAR's 10% food-commodity response (about 3.1% at 12 months) is close to the LP
elasticity for total food (0.40 × 10% = 4%).
