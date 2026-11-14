# 06 · Scenario analysis

## 1. Forecast or scenario?
A **forecast** says what is most likely, given what we know. A **scenario** says what would happen *if* something
specific occurred. Planners need both. A buying team asks "what if fertiliser rises 31%?", not "what's the
central forecast?"

## 2. Building scenarios from pass-through
For a one-off, permanent shock s in the month after the origin, the change in annual inflation h months later is

    Δπ_{t+h} = β_cost(h−1)·s_cost + β_energy(h−1)·s_energy + β_dep(h−1)·s_dep

β are the local-projection elasticities (lesson 03). A category's cost shock is the average of the shocks to its own commodity drivers,
because its cost index is their geometric mean.

```python
import pandas as pd
from ukgrocery.scenarios import scenario_delta
lp = pd.read_csv("results/lp_passthrough.csv"); lp = lp[lp["sample"] == "2002-2026"]
for shocks in [{"energy": 25}, {"fertiliser": 31}, {"sterling": -10}]:
    d = scenario_delta(lp, "vegetables", shocks)
    print(shocks, "→ vegetables, +12 months:", round(d[-1], 2), "pp")
```

## 3. Assumptions to state, every time
1. **Linearity:** a 20% shock has twice the effect of 10%. Large shocks may pass through faster (firms reprice when costs move a lot).
2. **Average history:** the β are average responses over 2002–2026. A new kind of shock may behave differently.
3. **Other things as usual:** the scenario adds to a baseline in which other drivers move as they typically do.
4. **Permanent level shift:** a spike that reverses would have a smaller effect.

## 4. Presets in this repo
| Scenario | Food inflation effect after 12 months |
|---|---|
| Fertiliser +31% (World Bank 2026 projection) | about +0.25 pp |
| Energy +25% | about +1.7 pp |
| Sterling −10% | about +1.4 pp |
| Grains +20% | about +0.9 pp |
| Middle East supply shock (energy +25%, fertiliser +31%, grains +10%) | about +2.4 pp |

Fertiliser's small direct effect is consistent with the VAR (lesson 04). Its influence runs mainly through crop
prices, which these scenarios treat as separate shocks.
