import pytest

from qros.config import load_config
from qros.sim.market import MarketConfig, build_market


@pytest.fixture(scope="session")
def market():
    return build_market(MarketConfig(seed=7))


@pytest.fixture(scope="session")
def catalog(market):
    return market.catalog()


@pytest.fixture()
def cfg():
    return load_config()
