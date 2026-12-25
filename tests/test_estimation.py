"""Can the estimators recover numbers we already know? Tested on made-up data."""

import numpy as np
import pandas as pd
import pytest

from chipscenarios import estimate, events


def test_palm_price_estimator_recovers_the_half_life():
    rng = np.random.default_rng(1)
    pull, vol, n = np.log(2) / 2, 0.26, 6000
    keep = np.exp(-pull / 12)
    x = [np.log(900)]
    for _ in range(n):
        x.append(np.log(900) + (x[-1] - np.log(900)) * keep + vol / 12**0.5 * rng.standard_normal())
    out = estimate.palm_price(pd.Series(np.exp(x)))
    assert out["half_life"] == pytest.approx(2, rel=0.2)
    assert out["price_volatility"] == pytest.approx(0.26, rel=0.05)


def test_chip_cycle_estimator_tells_calm_from_turbulent():
    rng = np.random.default_rng(2)
    wild, growth = False, []
    for _ in range(600):
        if rng.random() < (0.30 if wild else 0.06):
            wild = not wild
        growth.append(rng.normal(0.002, 0.15) if wild else rng.normal(0.033, 0.045))
    out = estimate.chip_cycle(pd.Series(growth), tries=20)
    assert out["calm_sd"] == pytest.approx(0.045, rel=0.2)
    assert out["turbulent_sd"] == pytest.approx(0.15, rel=0.2)
    assert out["leave_calm"] < out["leave_turbulent"]


def test_share_groups_never_include_a_market_index():
    """An earlier script averaged the indices in with the Indian shares and halved the results."""
    days = pd.bdate_range("2025-01-01", periods=300)
    rng = np.random.default_rng(4)
    r = pd.DataFrame(rng.normal(0, 0.001, (300, 4)), days, ["KAYNES", "CGPOWER", "NIFTY", "SOX"])
    r.loc[days[250], ["KAYNES", "CGPOWER"]] += 0.08
    found, _ = events.excess_return(100 * np.exp(r.cumsum()), "Indian chip makers", days[250])
    assert found == pytest.approx(0.08, abs=0.01)


def test_event_study_finds_a_planted_jump():
    rng = np.random.default_rng(3)
    days = pd.bdate_range("2025-01-01", periods=300)
    market, us = rng.normal(0, 0.01, 300), rng.normal(0, 0.015, 300)
    r = pd.DataFrame({"KLCI": market, "SOX": us}, days)
    for name in ("INARI", "UNISEM", "MPI", "KELINGTON", "VITROX"):
        r[name] = 1.1 * market + rng.normal(0, 0.005, 300)
    r.loc[days[250], ["INARI", "UNISEM", "MPI"]] += 0.10
    found, error = events.excess_return(100 * np.exp(r.cumsum()), "Malaysian packaging", days[250])
    assert found == pytest.approx(0.10, abs=0.02)
    assert found / error > 5
