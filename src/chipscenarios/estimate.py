"""Measures the model's [data] parameters from public series."""

import warnings

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression


def quarterly_growth(monthly):
    """Quarterly log growth, with the average effect of each season taken out."""
    q = monthly.index.asfreq("Q")
    total, months = monthly.groupby(q).sum(), monthly.groupby(q).count()
    growth = np.log(total[months == 3]).diff().dropna()
    season = growth.groupby(growth.index.quarter).transform("mean")
    return growth - season + growth.mean()


def chip_cycle(growth, tries=60):
    """Fit the calm and turbulent states by maximum likelihood (Hamilton 1989)."""
    np.random.seed(0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = MarkovRegression(growth.values, k_regimes=2, switching_variance=True).fit(search_reps=tries)
    calm, wild = np.argsort(fit.params[4:6])
    move = fit.regime_transition[:, :, 0]
    one_state = -len(growth) / 2 * (np.log(2 * np.pi * growth.var(ddof=0)) + 1)
    return {
        "calm_mean": fit.params[2 + calm], "calm_sd": fit.params[4 + calm] ** 0.5,
        "turbulent_mean": fit.params[2 + wild], "turbulent_sd": fit.params[4 + wild] ** 0.5,
        "leave_calm": 1 - move[calm, calm], "leave_turbulent": 1 - move[wild, wild],
        "quarters": len(growth), "log_likelihood_gain": fit.llf - one_state,
        "turbulent_probability": pd.Series(fit.smoothed_marginal_probabilities[:, wild], growth.index),
    }


def chip_trend(monthly):
    """Twenty-year trend (2006-25) read at 2026, its slope, and growth from 2005 to 2025."""
    year = (monthly.groupby(monthly.index.year).sum() / 1000).loc[:2025]
    recent = np.log(year.loc[2006:2025])
    slope, level = np.polyfit(recent.index - 2026, recent.values, 1)
    return {"trend_2026": np.exp(level), "trend_growth": slope,
            "growth": np.log(year[2025] / year[2005]) / 20}


def palm_price(price):
    """Half-life of a price spike and yearly volatility (Schwartz 1997)."""
    x = np.log(price)
    change = x.diff().dropna().values
    t = np.arange(len(change)) / 12
    fit = sm.OLS(change, sm.add_constant(np.column_stack([x.values[:-1], t]))).fit()
    pull = -12 * np.log(1 + fit.params[1])
    return {"half_life": np.log(2) / pull, "price_volatility": fit.resid.std(ddof=3) * 12**0.5,
            "months": len(change)}


def trade_beta(chips_to_india, world, start="2022-01", end="2026-10", lags=11):
    """How much of the world cycle reaches India.

    Yearly growth of three-month sums, with Newey-West errors because the windows overlap.
    """
    def growth(s):
        return np.log(s.loc[start:end].rolling(3).sum()).diff(12)

    d = pd.concat([growth(chips_to_india), growth(world)], axis=1).dropna()
    fit = sm.OLS(d.iloc[:, 0], sm.add_constant(d.iloc[:, 1])).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return {"beta": fit.params.iloc[1], "beta_sd": fit.bse.iloc[1],
            "unexplained_growth": fit.params.iloc[0], "observations": len(d)}


def basket_volatility(prices, names=("INARI", "UNISEM", "MPI"), days=250):
    """Yearly volatility of an equal-weighted basket of Malaysia's listed packagers."""
    r = np.log(prices[list(names)].dropna()).diff().tail(days).mean(axis=1)
    return r.std() * 252**0.5
