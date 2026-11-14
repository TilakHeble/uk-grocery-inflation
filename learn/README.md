# Learn: forecasting inflation with drivers, pass-through and scenarios

Six lessons on the econometrics behind this project, plus interview questions, a cheat sheet and a glossary. Every
code block runs from the repo root on the project's own data (`pip install -e ".[dev]"`, then `make data`).

Project 6a's course covered univariate forecasting, evaluation and hierarchical reconciliation. This one is about
**forecasting with explanatory variables, and measuring how shocks spread**: the toolkit of central banks, retailers'
pricing teams and economic consultancies.

| # | Lesson | You will be able to… |
|---|---|---|
| 01 | [Inflation arithmetic](01_inflation_arithmetic.md) | move between index, monthly and annual rates; explain base effects; aggregate with CPI weights |
| 02 | [Forecasting with drivers (ADL)](02_driver_models.md) | build a direct autoregressive-distributed-lag model without look-ahead; handle publication lags |
| 03 | [Local projections and pass-through](03_local_projections.md) | estimate how much of a cost shock reaches prices, and when, with honest standard errors |
| 04 | [VARs, identification and impulse responses](04_var.md) | fit a VAR, identify shocks by Cholesky ordering, read IRFs and variance decompositions |
| 05 | [Evaluating forecasts across regimes](05_evaluation_regimes.md) | compare models with relative RMSE and Diebold–Mariano tests; see why intervals fail in a new regime |
| 06 | [Scenario analysis](06_scenarios.md) | turn pass-through estimates into "what if" forecasts and state their assumptions |
| ✦ | [Interview questions](interview_questions.md) · [Cheat sheet](cheat_sheet.md) · [Glossary](glossary.md) | |

Further reading:
- Hyndman & Athanasopoulos, *FPP3*, chapter 10 (dynamic regression)
- Jordà (2005), "Estimation and inference of impulse responses by local projections"
- Stock & Watson (2001), "Vector autoregressions"
- Bank of England *Monetary Policy Report* boxes on food price pass-through
