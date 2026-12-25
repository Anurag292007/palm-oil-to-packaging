"""Palm oil prices and volumes (Section 11.4, Equation 4)."""

import numpy as np


def simulate_prices(p, years, n, rng):
    """Yearly average price, in logs. Prices are pulled back to a rising normal level.

    This is the Schwartz (1997) model, stepped month by month from November 2026.
    """
    pull = np.log(2) / p["half_life"]
    keep = np.exp(-pull / 12)
    step = p["price_volatility"] * np.sqrt((1 - keep**2) / (2 * pull))
    growth = rng.uniform(*p["price_trend"], n)
    normal_now = np.log(p["normal_price_2026"])

    price = np.full(n, np.log(p["price_now"]))
    out = np.empty((n, len(years)))
    for t in range(len(years)):
        total = np.zeros(n)
        for month in range(12):
            normal = normal_now + growth * (12 * t + month + 2) / 12
            price = normal + (price - normal) * keep + step * rng.standard_normal(n)
            total += np.exp(price)
        out[:, t] = np.log(total / 12)
    return out


def simulate_volumes(p, years, short, rng):
    """Tonnes shipped, in logs. Some years carry a political cut like the one in 2020."""
    n = len(short)
    growth = rng.uniform(*p["volume_growth"], n)
    chance = np.asarray(p["political_cut_chance"])[short]
    cut = rng.random((n, len(years))) < chance[:, None]
    trend = np.log(p["volume"]) + growth[:, None] * (np.asarray(years) - 2026)
    gap = np.full(n, np.log(p["volume_now"] / p["volume"]))   # distance from trend, fades year by year
    noise = np.empty((n, len(years)))
    for t in range(len(years)):
        gap = p["volume_carry_over"] * gap + p["volume_noise"] * rng.standard_normal(n)
        noise[:, t] = gap
    return trend + noise + np.log(1 - p["political_cut_size"]) * cut
