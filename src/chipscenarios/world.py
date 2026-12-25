"""World chip sales: a market that is either calm or turbulent (Sections 11.2 and 11.4)."""

import numpy as np


def yearly_shocks(cfg_world, n, n_years, rng):
    """Sum of four quarterly shocks a year. Their size depends on the market's state.

    The states follow Hamilton (1989): each quarter there is a fixed chance of moving
    from calm to turbulent or back.
    """
    w = cfg_world
    turbulent = rng.random(n) < w["start_turbulent"]
    out = np.zeros((n, n_years))
    for t in range(n_years):
        for _ in range(4):
            u = rng.random(n)
            leave = np.where(turbulent, w["leave_turbulent"], w["leave_calm"])
            turbulent = np.where(u < leave, ~turbulent, turbulent)
            size = np.where(turbulent, w["turbulent_sd"], w["calm_sd"])
            out[:, t] += size * rng.standard_normal(n)
    return out


def simulate_sales(cfg_world, years, n, rng):
    """Log of world chip sales in US$ trillion, one row per path and one column per year.

    Half the paths keep growing from today's level. The other half drift back toward the
    twenty-year trend. In a third of all paths, 2027 starts from the industry's forecast.
    """
    w = cfg_world
    shocks = yearly_shocks(w, n, len(years), rng)
    keeps_growing = rng.random(n) < w["weight_on_growth_path"]
    gap_kept = rng.uniform(*w["gap_kept"], n)
    uses_forecast = rng.random(n) < w["weight_on_industry_forecast"]

    trend = np.log(w["trend_2026"]) + w["trend_growth"] * (np.asarray(years) - 2026)
    level = np.full(n, np.log(w["sales_2026"]))
    gap = level - np.log(w["trend_2026"])
    out = np.empty((n, len(years)))
    for t in range(len(years)):
        centre = np.where(keeps_growing, level + w["growth"], trend[t] + gap_kept * gap)
        if t == 0:
            centre = np.where(uses_forecast, np.log(w["industry_forecast_2027"]), centre)
        level = centre + shocks[:, t]
        gap = level - trend[t]
        out[:, t] = level
    return out
