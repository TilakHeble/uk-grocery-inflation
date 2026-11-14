# Interview questions: inflation and driver-based forecasting

**1. Why forecast the log change and not the annual rate directly?**
Log changes add up across months, so a cumulative forecast from the origin plus the already-known part of the
12-month window gives the annual rate exactly. Base effects are handled automatically.

**2. What is a base effect?**
The annual rate falls (or rises) when an unusually large monthly change from a year ago drops out of the 12-month
window, even if current monthly changes are normal.

**3. How do you use explanatory variables without forecasting them too?**
Use direct forecasting: regress the outcome at t+h on drivers observed at t, with one model per horizon. Lags do the work.

**4. How do you make a backtest "real-time"?**
- Use only training rows whose target had happened by the origin.
- Respect publication lags (earnings lag about 6 weeks).
- Standardise with training data only.
- Use the data vintage available at the time, where possible. The repo's test checks this by tampering with the future.

**5. What's a local projection and when would you use it over a VAR?**
A local projection is one regression per horizon of the cumulative outcome on the shock, with controls. Use it when you care about a
robust response shape and don't trust a VAR's dynamics. Use HAC standard errors because the errors overlap.

**6. What does Cholesky ordering assume?**
That variables earlier in the ordering don't respond within the period to later ones. For example, world commodity prices don't
react within a month to UK food prices.

**7. AIC picked 1 lag. Why use 12?**
The economics (pass-through builds over 6–12 months) and the local projections show longer dynamics. A 1-lag VAR can't
represent them. Information criteria optimise in-sample fit, not the question being asked.

**8. Your model beats the benchmark on average. Is that enough?**
No. Check significance (Diebold–Mariano with HAC standard errors), check by horizon, and check the episodes that matter. Here
the driver model's advantage is largest during the 2021–23 surge, which is when forecasts are most valuable.

**9. Your prediction intervals covered 80% in calm times but 44% during the surge. What do you do?**
Report it honestly. Intervals built from past errors can't anticipate a new regime. Complement them with scenarios, and
consider weighting recent errors or regime-dependent variance.

**10. Should you forecast total food directly or add up categories?**
Test both. Here direct won, because category errors accumulate and the aggregate's driver is cleaner. In a different hierarchy
(NHS A&E, project 6a) reconciling the levels improved accuracy.

**11. How would a retailer use this?**
- Pass-through lags tell buyers how long they have before cost increases hit shelf prices.
- Scenarios size the exposure to a commodity spike.
- Category forecasts feed pricing and promotional planning.

**12. What changed in UK CPI in 2026 that matters for modelling?**
ONS introduced grocery scanner data in March 2026, and some price-quote microdata was discontinued. A methods change can
create breaks, so check for discontinuities (none were visible in March 2026 here) and monitor errors afterwards.
