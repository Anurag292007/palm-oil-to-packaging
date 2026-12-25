"""How late India's plants run and how quickly they fill (Section 10)."""

import numpy as np


def updated_delay(prior_mean, prior_sd, project_sd, observed, **_):
    """Bayes' rule for the usual delay, in months (Equation 1). Returns mean and spread."""
    precision = 1 / prior_sd**2 + len(observed) / project_sd**2
    mean = (prior_mean / prior_sd**2 + sum(observed) / project_sd**2) / precision
    return mean, precision**-0.5


def share_in_use(years_open, years_to_mature, peak_use, scale=1.55, power=1.6):
    """S-curve: slow start, quick climb, then levelling off below full capacity."""
    t = np.maximum(years_open, 0)
    return peak_use * (1 - np.exp(-((scale * t / years_to_mature) ** power)))


def _delay(rng, middle_and_spread, n):
    """A delay in years, drawn from a normal curve in months and never below zero."""
    return np.maximum(rng.normal(*middle_and_spread, n), 0) / 12


def simulate_plants(cfg, n=None, seed=None):
    """Simulate output each year from 2026 to 2040.

    Output is read at the middle of each year. Returns a dictionary of arrays with one
    row per path and one column per year:
    `jagiroad`, `approved` (all approved units), `packaging` (approved plus the second
    programme), all in million units a day, and `dholera` in thousand wafers a month.
    """
    p = cfg["plants"]
    n = n or cfg["run"]["plant_paths"]
    rng = np.random.default_rng(cfg["run"]["seed"] if seed is None else seed)
    year = np.arange(2026, cfg["run"]["last_year"] + 1)

    def output(capacity, opening, mature, peak):
        open_for = year[None, :] + 0.5 - np.reshape(opening, (-1, 1))
        use = share_in_use(open_for, mature[:, None], peak[:, None], p["curve_scale"], p["curve_power"])
        return np.reshape(capacity, (-1, 1)) * use

    def shape():
        return rng.triangular(*p["years_to_mature"], n), rng.triangular(*p["peak_use"], n)

    def late():
        return _delay(rng, p["further_delay"], n)

    def falls_short(peak, chance):
        """In a few paths the plant only ever reaches a fraction of its normal peak."""
        return np.where(rng.random(n) < chance, peak * rng.uniform(*p["failure_size"], n), peak)

    jag = p["jagiroad"]
    mature, peak = shape()
    jagiroad = output(jag["capacity"], jag["start"] + late(), mature, falls_short(peak, jag["failure_chance"]))

    approved = jagiroad.copy()
    for unit in p["others"]:
        opening = unit["start"] + (late() if unit["delayed"] else np.zeros(n))
        approved += output(unit["capacity"], opening, *shape())

    second = p["second_programme"]
    capacity = rng.triangular(*second["capacity"], n)
    packaging = approved + output(capacity, second["start"] + late(), *shape())

    d = p["dholera"]
    opening = d["start"] + _delay(rng, d["delay"], n)
    mature, peak = rng.triangular(*d["years_to_mature"], n), rng.triangular(*d["peak_use"], n)
    dholera = output(d["capacity"], opening, mature, falls_short(peak, d["failure_chance"]))

    return {"year": year, "jagiroad": jagiroad, "approved": approved,
            "packaging": packaging, "dholera": dholera, "dholera_opening": opening}


def erosion_rate(plants, approved_capacity, start=2027, end=2031):
    """How fast India's need for outside packaging shrinks each year (used in Section 11.6)."""
    need = 1 - np.median(plants["approved"], axis=0) / approved_capacity
    first, last = (need[list(plants["year"]).index(y)] for y in (start, end))
    return np.log(first / last) / (end - start)
