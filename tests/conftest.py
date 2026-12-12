import pandas as pd
import pytest

from ukgrocery.config import PANEL, WEIGHTS


@pytest.fixture(scope="session")
def panel():
    return pd.read_csv(PANEL, index_col=0, parse_dates=True)


@pytest.fixture(scope="session")
def weights():
    return pd.read_csv(WEIGHTS, index_col=0)
