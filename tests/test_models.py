import numpy as np
import pandas as pd

from ukgrocery.models import direct_forecast, forecast_all, seasonal_profile, to_yoy


def test_to_yoy_identity(panel):
    s = panel["cpi_food"].dropna()
    origin = pd.Timestamp("2019-06-01")
    actual_cum = 100 * np.log(s.shift(-np.arange(1, 13)[0]).loc[origin] / s.loc[origin])
    z = np.array([100 * np.log(s.loc[origin + pd.DateOffset(months=h)] / s.loc[origin]) for h in range(1, 13)])
    yoy = to_yoy(s, origin, z)
    expected = [100 * np.log(s.loc[origin + pd.DateOffset(months=h)] / s.loc[origin + pd.DateOffset(months=h - 12)])
                for h in range(1, 13)]
    assert np.allclose(yoy, expected)
    assert np.isclose(z[0], actual_cum)


def test_seasonal_profile_is_demeaned(panel):
    prof = seasonal_profile(np.log(panel["cpi_fruit"].dropna()), pd.Timestamp("2020-12-01"))
    assert len(prof) == 12 and abs(prof.sum()) < 1e-9


def test_direct_forecast_uses_no_future_data(panel):
    origin = pd.Timestamp("2021-09-01")
    base = direct_forecast(panel, "meat", origin)
    tampered = panel.copy()
    after = tampered.index > origin
    tampered.loc[after, "cpi_meat"] *= 3.0
    tampered.loc[after, "cost_meat"] *= 0.1
    tampered.loc[after, "energy_gbp"] *= 5.0
    assert np.allclose(base, direct_forecast(tampered, "meat", origin))


def test_ensemble_is_mean_and_rw_is_flat(panel):
    f = forecast_all(panel, "bread_cereals", pd.Timestamp("2018-03-01"))
    assert np.allclose(f["ensemble"], (f["sarima"] + f["adl"]) / 2)
    assert np.ptp(f["rw"]) == 0
