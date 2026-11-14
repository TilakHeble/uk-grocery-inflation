# UK Grocery Inflation by Category: Drivers, Pass-Through, Forecasts and Scenarios

[![ci](https://github.com/TilakHeble/uk-grocery-inflation/actions/workflows/ci.yml/badge.svg)](https://github.com/TilakHeble/uk-grocery-inflation/actions/workflows/ci.yml)
[![Live dashboard](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://uk-grocery-inflation.streamlit.app/)

**Where is UK food inflation heading for bread, meat, dairy, oils, fruit, vegetables and the rest? How much of a rise in
world commodity, energy or currency prices reaches the shelf, and how long does it take? And what if fertiliser, energy or
sterling move sharply from here?**

Driver-based time series forecasting and shock measurement for the **11 CPI food and soft-drink categories**:
- ONS consumer price indices (2001–September 2026)
- 24 World Bank commodity prices converted to sterling
- Bank of England exchange rates and ONS earnings.

The tools are a direct **ADL** (autoregressive distributed lag) model, **SARIMA**, an **ensemble**, **local projections**, a **VAR**
with impulse responses, **conformal intervals** and a **scenario engine**. Every choice is tested in a 66-origin rolling backtest.

> Project 6b in my one-project-per-model portfolio. **Model family: time series with explanatory drivers**
> (project 6a covered univariate forecasting and hierarchical reconciliation).

- 📊 **[Live dashboard](https://uk-grocery-inflation.streamlit.app/)**: forecasts by category, pass-through explorer and a "what if" scenario builder
- 📄 **[Executive summary](docs/executive_summary.md)** · [Model development document](docs/model_development_document.md) · [Validation report](docs/validation_report.md)
- 📓 **[notebooks/](notebooks/)**: four run notebooks: data and drivers, pass-through, forecasting backtest, forecast and scenarios
- 🎓 **[learn/](learn/README.md)**: a 6-lesson course on driver-based forecasting, local projections, VARs and scenario analysis, plus interview questions, a cheat sheet and a glossary

## Headline results

| | Finding |
|---|---|
| 📈 **Forecast** | UK food inflation is forecast to rise from **1.2% (Sep 2026) to about 5% by Sep 2027** (80% range 1.4–8.7%). In sterling, energy is up about 70% on the year and grain costs about 29% |
| 🎯 **Accuracy** | The ensemble beats "no change" for **all 11 categories and both totals**: 28% lower RMSE for total food, significant at 3 and 6 months ahead |
| ⚡ **Shocks** | During the 2021–23 surge the driver model's error for food was **3.5 points** vs 5.8 for "no change" and 6.2 for SARIMA. From September 2021 it forecast 6% a year ahead while the others said 1% (the outcome was 13.7%) |
| 🔁 **Pass-through** | 10% on world food commodities → **+3% on UK food prices within a year, +5% within two**. 10% off sterling → +2%. Oils & fats pass on fastest, soft drinks hardly at all |
| 🌍 **Origins** | After two years, world prices and sterling explain about **40%** of UK food price uncertainty |
| 🧪 **Scenarios** | Energy +25% → +1.7 points on food inflation in 12 months; sterling −10% → +1.4; fertiliser +31% → +0.25; a combined Middle East shock → +2.4 (food inflation about 7.4%) |

![Food forecast](docs/figures/04_food_forecast.png)

## Data

| Source | What | Coverage |
|---|---|---|
| ONS MM23 | CPI indices (2015 = 100) and annual weights for COICOP 01.1.1–01.2.2 and the food aggregates | 2001 – Sep 2026 |
| World Bank Pink Sheet | 24 monthly commodity prices (wheat, maize, rice, beef, chicken, lamb, soymeal, fish meal, four vegetable oils, banana, orange, sugar, cocoa, coffee ×2, tea, urea, DAP, potash, European gas, Brent) | to Oct 2026 |
| Bank of England | US$/£ and €/£ monthly averages | to Oct 2026 |
| ONS KAB9 | average weekly earnings | to Aug 2026 |

Each category gets a **cost index**: the geometric mean of its own commodity drivers in sterling. Bread & cereals uses wheat, maize and rice; oils & fats uses palm, sunflower, rapeseed and soybean oil.
Cost indices lead shelf prices by **6–12 months**:

![Lead-lag](docs/figures/01_lead_lag.png)

**Data contracts** run on every build: no gaps, no implausible monthly moves, and category weights that add up to the aggregates.
**March 2026 methods change:** ONS brought grocery scanner data into the CPI. The March 2026 monthly changes are within 1.5
standard deviations of each category's usual March, so no break is visible. Errors are monitored.

## Methods

| Model | Idea |
|---|---|
| No change | annual inflation stays where it is (the benchmark) |
| Own-history (AR) | direct regression on recent inflation + seasonal pattern |
| SARIMA | (1,1,0)(0,1,1)₁₂ on the log index |
| **ADL** | own history + the category's cost index (lags 0–12 months), energy, exchange rate, earnings: **direct, one model per horizon, no look-ahead** |
| **Ensemble** | SARIMA + ADL |

- **Pass-through:**
  - **Local projections** (Jordà 2005) for every category, h = 0–24 months, Newey–West standard errors. Commodities are in US$, so the exchange rate is a separate channel.
  - A **12-lag VAR** with Cholesky identification (world prices → sterling → UK food CPI), giving impulse responses and variance decomposition.
- **Intervals:** split conformal from the ensemble's own backtest errors, checked online.
- **Scenarios:** baseline + local-projection pass-through × shock.

## Results

### Backtest: relative RMSE vs "no change" (66 origins, 2010–2026, about 58,000 forecasts)
![Relative RMSE](docs/figures/03_rel_rmse.png)

| Total food | RMSE (all) | Calm periods | 2021–23 surge |
|---|---|---|---|
| No change | 3.39 | 2.73 | 5.78 |
| SARIMA | 2.96 | 1.85 | 6.15 |
| ADL (drivers) | 2.47 | 2.22 | **3.52** |
| **Ensemble** | **2.43** | **1.71** | 4.71 |

![Surge](docs/figures/03_surge.png)

### Pass-through
![Pass-through](docs/figures/02_lp_cost.png)

| 12-month pass-through (local projections) | Commodity costs | Sterling depreciation |
|---|---|---|
| Food (all) | 0.40 | 0.25 |
| Oils & fats | 0.37 | 0.45 |
| Meat | 0.27 | 0.13 |
| Coffee, tea & cocoa | 0.22 | 0.30 |
| Bread & cereals | 0.18 | 0.19 |
| Soft drinks & juices | −0.01 | 0.05 |

![VAR](docs/figures/02_var_irf.png)

### What I learned
- **Drivers earn their keep in shocks, not in calm periods.** Outside 2021–23 the price-history models beat the ADL. During the surge only
  the ADL saw it coming. The ensemble is best in calm periods and much better than SARIMA or "no change" during the surge.
- **The 2021–23 surge was big shocks at normal pass-through, not higher pass-through.** Total food's 12-month elasticity is
  0.40 with or without 2020–26.
- **Fertiliser matters through crops, not directly.** Its direct VAR effect on food prices isn't significant.
- **Adding up categories lost to forecasting the total directly** (relative RMSE 0.77 vs 0.72). That is the opposite of project 6a's NHS
  hierarchy. Test both.
- **Information criteria picked a 1-lag VAR**, which can't represent a pass-through that builds over 6–12 months. I used 12 lags and
  said why.
- **Intervals are calm-period intervals.** They covered 79% of outcomes (nominal 80%) outside the surge, but 44% during it. Scenarios
  cover what history can't.

### Forecast and scenarios
![Categories](docs/figures/04_categories.png)
![Scenarios](docs/figures/04_scenarios.png)

## Dashboard

```bash
streamlit run app/streamlit_app.py
```
- **Forecast:** any category, with 80% and 95% intervals and every model
- **All categories:** now vs 12 months
- **Pass-through:** local-projection curves by category, shock and sample, plus VAR responses
- **Scenario builder:** slide energy, grains, oils, meat & feed, sugar & cocoa, coffee & tea, fruit, fertiliser and sterling, and see the effect on every category
- **Backtest:** every model × series × metric, plus interval coverage

## Run it yourself

```bash
pip install -e ".[dev,dashboard]"
make data         # raw ONS / World Bank / BoE files -> monthly panel (data contracts run here)
make backtest     # 66 origins x 13 series x 5 models (~1 min on 2 cores)
make passthrough  # local projections + VAR
make forecast     # live forecasts, conformal intervals, scenario presets
make calibrate    # online interval coverage test
make notebooks
make test         # data, no-look-ahead, pass-through recovery, scenario linearity, outputs, dashboard, course
```

## Repository structure

```
src/ukgrocery/
  ingest.py       ONS MM23, World Bank Pink Sheet, BoE FX, ONS earnings
  contracts.py    data contracts
  panel.py        sterling conversion, category cost indices, monthly panel
  models.py       no change, AR, SARIMA, direct ADL, ensemble (no look-ahead)
  backtest.py     rolling-origin evaluation, direct vs bottom-up aggregates
  passthrough.py  local projections by category; VAR, IRFs, FEVD
  scenarios.py    scenario engine and presets
  forecast.py     live forecasts with conformal intervals
  calibrate.py    online interval coverage test
notebooks/        01 data & drivers · 02 pass-through · 03 forecasting backtest · 04 forecast & scenarios
docs/             executive summary · model development document · validation report · figures
learn/            6 lessons + interview questions, cheat sheet, glossary
app/              Streamlit dashboard
tests/            pytest suite (run in CI)
data/raw/         ONS MM23 & MM22, World Bank monthly prices, BoE FX, ONS earnings
results/          forecasts, backtest, pass-through, VAR, scenarios, interval coverage
```

## Limitations
- National, monthly, category-level only: no retailer, product or regional detail.
- Commodity proxies are weak for fruit and soft drinks.
- ONS producer prices (processing and packaging costs) end at January 2025 in the source file, so they are not used.
- Scenarios assume linear pass-through at historical average speed.
- Little data yet after the March 2026 switch to scanner data.

---
*Data: ONS (Open Government Licence v3.0); World Bank Commodity Price Data (CC BY 4.0); Bank of England.*
