"""200,000 simulated futures for trade (Section 11.4, Equation 3)."""

from dataclasses import dataclass

import numpy as np

from . import palm, scenarios, world
from .config import years as config_years


@dataclass
class Futures:
    """One row per path, one column per year. Everything ending in `_log` is a logarithm."""

    years: list
    short: np.ndarray       # 0 to 3 for S1 to S4
    long: np.ndarray        # 0 to 3 for L1 to L4
    world_log: np.ndarray   # world chip sales, US$ trillion
    chips_log: np.ndarray   # chips and computers, Malaysia to India, US$ billion
    palm_log: np.ndarray    # palm oil, Malaysia to India, US$ billion
    drift: np.ndarray       # running total of the scenario's drift
    shock: np.ndarray       # running total of other changes in India's share
    price_log: np.ndarray   # palm oil price
    volume_log: np.ndarray  # palm oil volume

    def column(self, year):
        return self.years.index(year)

    def range(self, name, year, keep=None, quantiles=(0.1, 0.5, 0.9)):
        """Low, middle and high estimate of a series in one year."""
        values = getattr(self, f"{name}_log")[:, self.column(year)]
        if keep is not None:
            values = values[keep]
        return np.exp(np.quantile(values, quantiles))

    def chance_chips_exceed_palm(self, year, keep=None, chips_scale=1.0):
        """Share of paths in which chips and computers are worth more than palm oil."""
        c = self.column(year)
        ahead = self.chips_log[:, c] + np.log(chips_scale) > self.palm_log[:, c]
        return ahead[keep].mean() if keep is not None else ahead.mean()


def simulate_trade(cfg, n=None, seed=None, short_odds=None, links=None):
    """Run the projection model.

    Each block of randomness has its own stream, so changing the scenario odds leaves
    the chip cycle and palm oil prices untouched and comparisons are fair.
    """
    n = n or cfg["run"]["paths"]
    seed = cfg["run"]["seed"] if seed is None else seed
    yrs = config_years(cfg)
    sc, tr = cfg["scenarios"], cfg["trade"]
    rng_scenario, rng_world, rng_share, rng_price, rng_volume = (
        np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(5)
    )

    short, long = scenarios.draw_paths(
        sc["short_odds"] if short_odds is None else short_odds,
        sc["links"] if links is None else links, n, rng_scenario)

    world_log = world.simulate_sales(cfg["world_chips"], yrs, n, rng_world)

    # India's share: scenario drift (one draw per period) plus a yearly shock
    d_short = rng_share.triangular(*np.asarray(sc["short_drift"])[short].T)
    d_long = rng_share.triangular(*np.asarray(sc["long_drift"])[long].T)
    is_short = np.asarray(yrs) <= sc["last_short_year"]
    drift = np.where(is_short, d_short[:, None], d_long[:, None]).cumsum(axis=1)
    shock = (tr["share_shock"] * rng_share.standard_normal((n, len(yrs)))).cumsum(axis=1)
    beta = rng_share.normal(tr["beta"], tr["beta_sd"], n)

    world_change = world_log - np.log(cfg["world_chips"]["sales_2026"])
    chips_log = np.log(tr["chips_and_computers_2026"]) + beta[:, None] * world_change + drift + shock

    price_log = palm.simulate_prices(cfg["palm_oil"], yrs, n, rng_price)
    volume_log = palm.simulate_volumes(cfg["palm_oil"], yrs, short, rng_volume)
    palm_log = price_log + volume_log - np.log(1000)   # US$ a tonne x million tonnes -> US$ billion

    return Futures(yrs, short, long, world_log, chips_log, palm_log, drift, shock, price_log, volume_log)


def what_drives_uncertainty(f, year):
    """Share of the spread in chips relative to palm oil that each cause explains (Figure 22)."""
    c = f.column(year)
    ratio = f.chips_log[:, c] - f.palm_log[:, c]
    causes = {
        "World chip cycle": f.world_log, "Politics: which scenario": f.drift,
        "Other changes in share": f.shock, "Palm oil price": f.price_log,
        "Palm oil volumes, disputes": f.volume_log,
    }
    r2 = {k: np.corrcoef(v[:, c], ratio)[0, 1] ** 2 for k, v in causes.items()}
    total = sum(r2.values())
    return {k: v / total for k, v in r2.items()}
