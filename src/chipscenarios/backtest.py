"""A model should earn trust before it is used (Section 11.3)."""

import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from . import world


def _arima(y, h):
    return sm.tsa.ARIMA(y, order=(0, 1, 1)).fit().forecast(h)[-1]


def _kalman(y, h):
    return sm.tsa.UnobservedComponents(y, "lldtrend").fit(disp=False).forecast(h)[-1]


def _smoothing(y, h):
    return ExponentialSmoothing(y, trend="add", damped_trend=True).fit().forecast(h)[-1]


RULES = {
    "No change from this month": lambda y, h: y[-1],
    "Past trend continues": lambda y, h: y[-1] + h * (y[-1] - y[0]) / (len(y) - 1),
    "Average of the last three months": lambda y, h: y[-3:].mean(),
    "Exponential smoothing": _smoothing,
    "ARIMA (0,1,1)": _arima,
    "Kalman filter with trend": _kalman,
}


def forecast_contest(series, first_forecast="2024-07", horizons=(1, 3, 6)):
    """Typical forecasting error (x100, roughly per cent) for each rule. Lower is better.

    Each month from July 2024, every rule sees only the months before it and forecasts ahead.
    """
    y = np.log(series.dropna())
    start = y.index.get_loc(pd.Period(first_forecast, "M"))
    errors = {rule: {h: [] for h in horizons} for rule in RULES}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for now in range(start, len(y)):
            for h in horizons:
                if now + h - 1 < len(y):
                    for rule, forecast in RULES.items():
                        errors[rule][h].append(y.values[now + h - 1] - forecast(y.values[:now], h))
    return pd.DataFrame({rule: {h: 100 * np.sqrt(np.mean(np.square(e[h]))) for h in horizons}
                         for rule, e in errors.items()}).T


def range_coverage(monthly, cfg_world, first=2005, last=2025, horizons=(1, 2, 3, 4),
                   n=20_000, seed=0):
    """How often the model's 80% range for world chip sales held the truth.

    The model is started in each past year with the trend and growth known at the time, and
    with the market's long-run chance of being turbulent.
    The two market states come from the full record, so this test is easier than a real one.
    """
    sales = monthly.groupby(monthly.index.year).sum() / 1000
    sales = sales[sales.index <= last]
    leave_calm, leave_turbulent = cfg_world["leave_calm"], cfg_world["leave_turbulent"]
    hits = {h: [] for h in horizons}
    for origin in range(first, last):
        past = np.log(sales.loc[origin - 20 + 1: origin])
        slope, level = np.polyfit(past.index - origin, past.values, 1)
        w = dict(cfg_world, sales_2026=sales[origin], trend_2026=np.exp(level), trend_growth=slope,
                 growth=np.log(sales[origin] / sales[origin - 20]) / 20 if origin > 2005 else past.diff().mean(),
                 weight_on_industry_forecast=0.0, start_turbulent=leave_calm / (leave_calm + leave_turbulent))
        ahead = [2026 + h for h in horizons]      # the model counts years from its starting point
        paths = world.simulate_sales(w, ahead, n, np.random.default_rng(seed + origin))
        for j, h in enumerate(horizons):
            if origin + h <= last:
                low, high = np.quantile(paths[:, j], [0.1, 0.9])
                hits[h].append(low <= np.log(sales[origin + h]) <= high)
    return {h: float(np.mean(v)) for h, v in hits.items()}
