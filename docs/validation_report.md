# Validation report

## 1. Summary
| Area | Result | Rating |
|---|---|---|
| Data integrity | contracts pass; class weights add up to both aggregates every year | 🟢 |
| No look-ahead | forecasts unchanged when all post-origin data are altered (tested) | 🟢 |
| Point accuracy | ensemble beats "no change" for all 15 series (relative RMSE 0.63–0.89) | 🟢 |
| Significance | total food: DM p = 0.016 (h=3), 0.049 (h=6), 0.17 (h=12) | 🟡 weaker at 12 months |
| Shock performance | 2021–23 surge: ADL 3.5 pp vs 5.8 (no change), 6.2 (SARIMA) for food | 🟢 |
| Pass-through | LP recovers a known synthetic pass-through within 0.06 (tested); LP and VAR broadly agree | 🟢 |
| Intervals | 79% / 90% coverage (nominal 80 / 95) outside the surge; 44% / 65% during it | 🟡 regime risk |
| Weak categories | fruit (ADL worse than no change), soft drinks (pass-through ≈ 0) | 🟡 documented |
| Scope | national, monthly; producer prices unavailable after Jan 2025 | 🟡 |

## 2. Implementation checks (automated)
- **Ingest:** every category present and monthly; 2015 average = 100; class weights add up to the aggregates; recent commodity data present; sterling conversion exact.
- **Contracts:** an artificial 50% rebasing jump is rejected.
- **Models:**
  - the cumulative-to-annual conversion matches the definition exactly
  - seasonal profiles sum to zero
  - **multiplying all post-origin CPI, cost and energy data by 3 leaves the forecast unchanged**
  - the ensemble is the mean of its members.
- **Pass-through:** on synthetic data with a true cumulative pass-through of 0.30 spread over 6 months, the local projection estimates
  close to 0 on impact and 0.30 ± 0.06 by month 8.
- **Scenarios:** a zero shock gives zero change; effects add linearly; a shock hits only the categories that use that driver.
- **Outputs:** intervals ordered; forecasts complete; the ensemble beats "no change" everywhere; ADL wins the surge for total food.
- **Dashboard:** runs, and responds to category and scenario inputs (Streamlit AppTest).
- **Course:** every `learn/` code block executes.

## 3. Backtest (66 origins, h = 1–12)

### Relative RMSE vs "no change"
| Series | ar | sarima | adl | ensemble |
|---|---|---|---|---|
| Bread & cereals | **0.81** | 0.85 | 0.96 | 0.84 |
| Meat | 0.81 | 0.85 | 0.96 | **0.78** |
| Fish | 0.74 | 0.76 | 0.80 | **0.68** |
| Milk, cheese & eggs | **0.77** | 0.84 | 0.79 | **0.77** |
| Oils & fats | 0.88 | **0.83** | 1.04 | 0.85 |
| Fruit | 0.93 | **0.82** | 1.22 | 0.89 |
| Vegetables | 0.97 | 0.89 | 1.00 | **0.80** |
| Sugar & confectionery | 0.87 | 0.88 | **0.73** | 0.77 |
| Other food | 0.90 | 0.90 | **0.79** | 0.80 |
| Coffee, tea & cocoa | 0.84 | 0.85 | 0.67 | **0.63** |
| Soft drinks & juices | 0.86 | 0.89 | 0.84 | **0.80** |
| **Food (direct)** | 0.81 | 0.87 | 0.73 | **0.72** |
| Food (bottom-up) | 0.86 | 0.89 | 0.80 | 0.77 |
| Food & bev (direct) | 0.80 | 0.87 | **0.71** | **0.71** |
| Food & bev (bottom-up) | 0.86 | 0.90 | 0.76 | 0.76 |

The ensemble is the best or near-best model, and never worse than "no change". The single best model varies by category.
Choosing per category would risk selection bias, so the ensemble is used everywhere.

### Total food: by regime
| Model | RMSE (all) | RMSE outside surge | RMSE 2021–23 surge | Bias |
|---|---|---|---|---|
| no change | 3.39 | 2.73 | 5.78 | 0.01 |
| ar | 2.73 | 1.93 | 5.25 | 0.15 |
| sarima | 2.96 | 1.85 | 6.15 | −0.05 |
| adl | 2.47 | 2.22 | **3.52** | −0.36 |
| **ensemble** | **2.43** | **1.71** | 4.71 | −0.20 |

The price-history models do better in calm periods; drivers matter in shocks. The ensemble balances the two.

### Direct vs bottom-up
For both aggregates, direct forecasts beat weighted category forecasts (0.72 vs 0.77 for food). Category errors accumulate,
and chain-linked weights make the weighted sum an approximation.

## 4. Pass-through (local projections, full sample, 12 months)
| Category | Commodity costs | Energy | Sterling depreciation |
|---|---|---|---|
| Food (all) | 0.40 | 0.03 | 0.25 |
| Oils & fats | 0.37 | 0.05 | 0.45 |
| Meat | 0.27 | 0.08 | 0.13 |
| Coffee, tea & cocoa | 0.22 | 0.09 | 0.30 |
| Bread & cereals | 0.18 | 0.06 | 0.19 |
| Soft drinks | −0.01 | 0.08 | 0.05 |

**Regime check:**
- Total food's 12-month commodity pass-through is unchanged between 2002–2019 and 2002–2026 (0.40 / 0.40).
- Meat (0.41 → 0.27) and oils & fats (0.54 → 0.37) are lower with recent years included.

**VAR (12 lags), cumulative response of food CPI to a 10% shock:**

| Shock | 12 months | 24 months |
|---|---|---|
| Food commodities | +3.1% (90% band 1.6–4.6) | +5.4% (2.5–8.5) |
| Sterling depreciation | +2.2% (0.6–3.8) | +2.1% (−0.9 to 4.8) |
| Energy | +0.7% (0.3–1.1) | +1.1% (0.3–1.9) |
| Fertiliser | +0.1% (−0.3 to 0.6) | +0.4% (−0.3 to 1.2), not significant |

**FEVD at 24 months:** energy 13%, food commodities 16%, fertiliser 3%, sterling 8%, own shocks 59%.

## 5. Intervals (online conformal test)
| Window | Period | 80% coverage | 95% coverage |
|---|---|---|---|
| expanding (chosen) | outside surge | 79% | 90% |
| expanding | 2021–23 surge | 44% | 65% |
| rolling 20 | outside surge | 73% | 85% |
| rolling 20 | 2021–23 surge | 43% | 60% |

Intervals from past errors can't anticipate a regime that history didn't contain. The dashboard and docs say so,
and the scenario engine is the tool for tail risk.

## 6. Limitations
1. Commodity proxies are weak for fruit and soft drinks.
2. Pass-through is assumed linear and constant over the forecast horizon. Very large shocks may pass through faster.
3. Producer prices, which would capture processing and packaging costs, are unavailable after January 2025 in the source file.
4. No retailer margin, labour-cost detail or regulatory change (such as the sugar levy) is modelled beyond aggregate earnings.
5. The scanner-data methods change (March 2026) leaves little post-change data. Errors should be monitored.
