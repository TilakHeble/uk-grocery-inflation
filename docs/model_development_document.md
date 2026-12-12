# Model development document

## 1. Purpose and scope
| Component | Purpose | Status |
|---|---|---|
| Category forecasts | annual CPI inflation, 1–12 months ahead, for 11 food & soft-drink categories and 2 aggregates | analytical / planning support |
| Pass-through estimates | cumulative response of each category to commodity, energy and exchange-rate shocks | analytical |
| Scenario engine | conditional forecasts for user-specified shocks | decision support; assumptions stated |

Out of scope: product-level or retailer-specific prices, and regional prices.

## 2. Data
| Source | Series | Coverage |
|---|---|---|
| ONS MM23 | CPI indices (2015 = 100) for COICOP 01.1.1–01.2.2, 01.1, 01; annual weights | 1988–Sep 2026 (used from 2001) |
| World Bank Pink Sheet | 24 monthly commodity prices (US$) | 1960–Oct 2026 |
| Bank of England | XUMAUSS (US$ per £), XUMAERS (€ per £), monthly averages | 2000–Oct 2026 |
| ONS KAB9 | average weekly earnings, total pay | 2000–Aug 2026 |

- **Driver mapping** (`config.CATEGORIES`): each category maps to its commodity drivers. For example, bread & cereals maps to wheat, maize and rice; oils & fats to palm, sunflower, rapeseed and soybean oil.
- **Excluded series:** World Bank barley and shrimp were dropped because they stop before 2026.
- **Cost index:** the geometric mean of the drivers in sterling, each rebased to 2015 = 100.
- **Energy and fertiliser:** separate indices (gas Europe + Brent; urea, DAP, potash).
- **Producer prices** (ONS MM22) end at January 2025 in the source file and are not used.

**Data contracts** (`contracts.py`):
- no gaps in the monthly index
- positive CPI
- no monthly CPI move over 15% (catches rebasing or parsing errors)
- class weights add up to both aggregates every year
- complete driver series.

They run on every build and in CI.

**Methods change.** ONS introduced grocery scanner data in March 2026. The March 2026 monthly changes are within 1.5 standard deviations of each
category's 2015–25 March average. No break is visible.

## 3. Forecasting models (`models.py`)
Target: annual inflation at t+h, as 100·log(P_{t+h}/P_{t+h−12}). Every model forecasts the cumulative log change from origin t
and adds the known part of the window.

| Model | Specification |
|---|---|
| rw | annual rate unchanged |
| ar | direct ridge-stabilised OLS for each h: [cumulative change − seasonal part] on own 12-month and 3-month (annualised) inflation |
| sarima | ARIMA(1,1,0)(0,1,1)₁₂ on 100·log index, 2003 onwards |
| adl | `ar` + annual change in the category cost index at lags 0/3/6/9/12, energy at lags 0/6/12, US$/£ at lags 0/6, earnings growth lagged 2 months |
| ensemble | mean of sarima and adl |

- **Seasonal part:** the sum, over the h target calendar months, of mean monthly log changes over the last 8 years, demeaned.
- **Standardisation:** on the training window only.
- **Training rows:** limited to origin + h ≤ forecast origin.
- **Ridge penalty:** 1e-3·n, for numerical stability.

## 4. Pass-through (`passthrough.py`)
**Local projections**, for h = 0…24, for each category and for total food:
- Dependent variable: 100·(log P_{t+h} − log P_{t−1}).
- Regressed on Δ cost index (US$), Δ energy (US$) and sterling depreciation (−Δ log US$/£).
- Controls: 12 lags of each, plus month dummies.
- Newey–West standard errors with h+1 lags.
- Two samples: 2002–2026 and 2002–2019.

**VAR:**
- Variables: Δlog energy, food commodities and fertiliser (US$), sterling depreciation, UK food CPI, with month dummies.
- 12 lags. AIC chose 1, which can't represent 6–12-month pass-through.
- Cholesky ordering as listed.
- Cumulative orthogonalised IRFs scaled to a 10% shock, with 90% Monte Carlo bands (500 draws), and FEVD.

## 5. Scenarios (`scenarios.py`)
- Δπ_{t+h} = β_cost(h−1)·s_cost + β_energy(h−1)·s_energy + β_dep(h−1)·s_dep, using full-sample local-projection β and log-point shocks.
- A category's cost shock is the mean of the shocks to its drivers.
- Aggregates use current CPI weights.
- Five presets:
  - fertiliser +31%, the World Bank 2026 projection
  - energy +25%
  - sterling −10%
  - grains +20%
  - combined.

## 6. Evaluation
- **Rolling origin:** quarterly from March 2010 to June 2026 (66 origins), h = 1…12.
- **Metrics:** RMSE, MAE and bias (percentage points); relative RMSE against rw; RMSE separately for the July 2021–December 2023 surge; Diebold–Mariano tests with HAC standard errors.
- **Aggregates:** forecast directly and bottom-up (weighted classes).

## 7. Prediction intervals (`forecast.py`, `calibrate.py`)
- **Construction:** split conformal. The live forecast adds the 2.5/10/90/97.5th percentiles of the ensemble's backtest errors, by series and horizon.
- **Online test:** at each origin, use only errors realised by then. Expanding and rolling-20 windows were compared; expanding was chosen (closer to nominal).

## 8. Software
- Package `ukgrocery`.
- `make data backtest passthrough forecast calibrate notebooks`.
- CI: ruff, panel rebuild through the data contracts, then pytest (data, no-look-ahead, LP recovery on synthetic data, scenario linearity, outputs, dashboard, course).
