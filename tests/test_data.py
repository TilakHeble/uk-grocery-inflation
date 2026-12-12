import numpy as np
import pandas as pd
import pytest

from ukgrocery.config import CATEGORIES, MM23
from ukgrocery.contracts import ContractError, validate_panel
from ukgrocery.ingest import load_commodities, load_cpi, load_weights

pytestmark = pytest.mark.skipif(not MM23.exists(), reason="raw data absent")


def test_cpi_has_every_class_monthly():
    cpi = load_cpi()
    assert set(CATEGORIES) <= set(cpi.columns) and {"food", "food_bev"} <= set(cpi.columns)
    body = cpi.loc["2001":].dropna()
    assert len(pd.date_range(body.index.min(), body.index.max(), freq="MS")) == len(body)
    assert abs(cpi.loc["2015", "food"].mean() - 100) < 0.5  # 2015 = 100


def test_class_weights_add_up_to_aggregates():
    w = load_weights().loc[2001:]
    food = w[[k for k, v in CATEGORIES.items() if v[0].startswith("01.1.")]].sum(axis=1)
    assert (food - w["food"]).abs().max() < 0.6
    assert (w[list(CATEGORIES)].sum(axis=1) - w["food_bev"]).abs().max() < 0.6


def test_commodities_parsed_with_recent_data():
    c = load_commodities()
    assert c.index.max() >= pd.Timestamp("2026-01-01")
    for drivers in (v[2] for v in CATEGORIES.values()):
        assert c.loc["2025", drivers].notna().all().all()


def test_panel_passes_contract(panel, weights):
    validate_panel(panel.loc[: panel["cpi_food"].last_valid_index()], weights)


def test_contract_catches_a_rebasing_error(panel, weights):
    bad = panel.loc[: panel["cpi_food"].last_valid_index()].copy()
    bad.loc["2020-01-01":, "cpi_meat"] *= 1.5
    with pytest.raises(ContractError, match="implausible"):
        validate_panel(bad, weights)


def test_costs_are_in_sterling(panel):
    # sterling price = dollar price / (US$ per £)
    c = load_commodities()
    m = pd.Timestamp("2024-06-01")
    assert np.isclose(panel.loc[m, "wheat_gbp"], c.loc[m, "wheat"] / panel.loc[m, "usd_per_gbp"])
