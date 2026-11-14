import numpy as np
import pandas as pd

from ukgrocery.config import RESULTS


def test_forecast_file_is_complete_and_intervals_ordered():
    fc = pd.read_csv(RESULTS / "forecast.csv")
    assert fc.series.nunique() == 13 and fc.h.max() == 12
    assert (fc.lo95 <= fc.lo80).all() and (fc.lo80 <= fc.hi80).all() and (fc.hi80 <= fc.hi95).all()
    assert np.allclose(fc.forecast, (fc.sarima + fc.adl) / 2)


def test_ensemble_beats_no_change_for_every_series():
    s = pd.read_csv(RESULTS / "backtest_summary.csv")
    e = s[s.model == "ensemble"].set_index("series").rel_RMSE_vs_rw
    assert (e < 1).all(), e[e >= 1]


def test_driver_model_wins_the_surge_for_total_food():
    s = pd.read_csv(RESULTS / "backtest_summary.csv").set_index(["series", "model"])["RMSE_2021-23 surge"]
    assert s[("food", "adl")] < s[("food", "rw")] and s[("food", "adl")] < s[("food", "sarima")]


def test_scenarios_add_up():
    sc = pd.read_csv(RESULTS / "scenarios.csv")
    assert np.allclose(sc.scenario_forecast, sc.baseline + sc.delta)
