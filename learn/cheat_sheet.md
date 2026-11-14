# Cheat sheet: inflation forecasting with drivers

## Arithmetic
- monthly % ≈ 100·Δlog P · annual % ≈ 100·(log P_t − log P_{t−12}) · annual = sum of 12 monthly log changes
- annual rate at t+h = forecast cumulative change from t + known part [log P_t − log P_{t+h−12}]
- aggregate annual inflation ≈ Σ wᵢπᵢ / Σ wᵢ (chain-linked, so approximate)

## Models
| Model | Use |
|---|---|
| No change (random walk on the annual rate) | the benchmark |
| SARIMA on the log index | price history only |
| ADL, direct | own lags + lagged drivers, one regression per horizon |
| Local projections | cumulative response to a shock, horizon by horizon, HAC standard errors |
| VAR + Cholesky | joint dynamics; IRFs and FEVD; ordering = identification assumption |
| Scenario | baseline + Σ β(h)·shock |

## Checks
- Training rows: origin + h ≤ forecast origin
- Publication lags respected
- Commodities in US$ and the exchange rate separate (clean channels)
- HAC standard errors for overlapping h-step errors
- Relative RMSE by horizon, by regime; Diebold–Mariano test
- Online coverage test for intervals; report regime failures
- Direct vs bottom-up aggregate: test both
