# Executive summary

**UK grocery inflation by category: what drives it, how fast costs reach the shelf, and where it is heading**

## The question
For each of the 11 CPI food and soft-drink categories, what will annual inflation be over the next 12 months? How
much of a shock to commodities, energy or sterling reaches shelf prices, and how long does it take?

## Why it matters
Food inflation peaked at **19.6% in March 2023** and fell to 1.2% by September 2026. But in the 12 months to September 2026:
- energy prices in sterling rose about 70%
- grain costs rose about 29%
- fertiliser prices spiked earlier in 2026.

Pricing and buying teams, and anyone planning household budgets, need to know whether that will reach the shelf, by when, and by how much.

## What was done
- **Data:**
  - ONS consumer price indices and weights (11 categories, 2001–September 2026)
  - World Bank commodity prices (24 commodities, to October 2026), converted to sterling
  - Bank of England exchange rates and ONS earnings
- **Cost indices:** one per category, built from its own commodity drivers. They lead shelf prices by 6–12 months.
- **Forecasting:** five models (no change, own-history regression, SARIMA, a commodity-driven ADL, and an ensemble), scored in a
  **66-origin rolling backtest** (2010–2026, about 58,000 forecasts). Every model was checked for look-ahead.
- **Pass-through:** local projections for every category, plus a VAR on world prices, sterling and UK food CPI.
- **Scenarios:** five presets, plus an interactive builder in the dashboard.

## Results

| | |
|---|---|
| **Accuracy** | The ensemble beats "no change" for **every** category and both totals: 28% lower RMSE for total food. The gain is statistically significant at 3 and 6 months (Diebold–Mariano p = 0.02, 0.05) |
| **The surge test** | During 2021–23 the driver model had a **3.5-point** RMSE for food, against 5.8 for "no change" and 6.2 for SARIMA. From September 2021 it forecast 6% inflation a year ahead while the others said 1% (the outcome was 13.7%) |
| **Pass-through** | A 10% rise in world food commodities raises UK food prices by about **3% within 12 months and 5% within 24**. A 10% fall in sterling adds about 2%. Pass-through is fastest for oils & fats (0.37 per 1% within a year) and weakest for soft drinks |
| **Origins** | After 2 years, world prices and sterling explain about **40%** of UK food price uncertainty |
| **Regime** | The 2021–23 surge didn't raise pass-through rates. It was bigger shocks passing through at the usual speed |

## The forecast (from September 2026)
- Total food inflation is forecast to rise from **1.2% to about 5.0% by September 2027** (80% range 1.4–8.7%).
- Every category is forecast higher; oils & fats (7.0%), fish and other food (6.6%) lead.
- Scenario effects on top of the baseline after 12 months:
  - energy +25%: +1.7 points
  - sterling −10%: +1.4 points
  - fertiliser +31% (World Bank projection): +0.25 points
  - a combined Middle East shock: +2.4 points (food inflation about 7.4%).

## Recommendations
1. **Watch energy and grains now.** The drivers already in the data point to food inflation rising through 2027. The lags
   give 6–12 months to plan.
2. **Use the driver model for turning points and the ensemble for central forecasts.** In calm periods the price-history
   models do as well; in shocks only the drivers see it coming.
3. **Treat the intervals as calm-period ranges.** They were well calibrated outside the surge (79% coverage for 80%) but
   covered only 44% during it. Use scenarios for tail risk.
4. **Monitor errors after the March 2026 switch to scanner data.** No break is visible yet.

## Limits
- Monthly, national, category-level data only.
- Commodity proxies are weak for fruit and soft drinks.
- ONS producer price data in the source file stops at January 2025, so it isn't used.
- Scenarios assume linear, average-history pass-through.
