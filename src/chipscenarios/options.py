"""Why governments sign notes and put off treaties: the value of waiting (Section 11.6)."""

import numpy as np
from scipy.stats import norm


def worth_needed(interest, erosion, volatility):
    """What a project must be worth per dollar of cost before committing beats waiting.

    Dixit and Pindyck (1994), Equation 6 in the paper. No deadline.
    """
    a = (interest - erosion) / volatility**2
    b = 0.5 - a + np.sqrt((a - 0.5) ** 2 + 2 * interest / volatility**2)
    return b / (b - 1)


def tree_value(worth, cost, interest, erosion, volatility, years, steps=1000, early=True):
    """Value of the right to invest, from a decision tree (Cox, Ross and Rubinstein 1979)."""
    dt = years / steps
    up = np.exp(volatility * np.sqrt(dt))
    p = (np.exp((interest - erosion) * dt) - 1 / up) / (up - 1 / up)
    discount = np.exp(-interest * dt)
    value = np.maximum(worth * up ** np.arange(-steps, steps + 1, 2.0) - cost, 0)
    for step in range(steps - 1, -1, -1):
        value = discount * (p * value[1:] + (1 - p) * value[:-1])
        if early:
            value = np.maximum(value, worth * up ** np.arange(-step, step + 1, 2.0) - cost)
    return value[0]


def black_scholes(worth, cost, interest, erosion, volatility, years):
    """Value of the same right if it can only be used on the last day. Used as a check."""
    spread = volatility * np.sqrt(years)
    d1 = (np.log(worth / cost) + (interest - erosion + volatility**2 / 2) * years) / spread
    return (worth * np.exp(-erosion * years) * norm.cdf(d1)
            - cost * np.exp(-interest * years) * norm.cdf(d1 - spread))


def worth_needed_by_deadline(interest, erosion, volatility, years, steps=1000):
    """The same bar when the decision has a deadline. Found by bisection on the tree."""
    low, high = 1.0, worth_needed(interest, erosion, volatility) * 1.2
    for _ in range(40):
        mid = (low + high) / 2
        waiting_is_better = tree_value(mid, 1, interest, erosion, volatility, years, steps) > mid - 1 + 1e-9
        low, high = (mid, high) if waiting_is_better else (low, mid)
    return (low + high) / 2


def simulated_value(worth, cost, interest, erosion, volatility, years, steps=50, n=100_000, seed=0):
    """The same value from simulated paths (Longstaff and Schwartz 2001). A second check."""
    rng = np.random.default_rng(seed)
    dt = years / steps
    z = rng.standard_normal((n // 2, steps))
    z = np.vstack([z, -z])
    path = worth * np.exp(np.cumsum((interest - erosion - volatility**2 / 2) * dt
                                    + volatility * np.sqrt(dt) * z, axis=1))
    cash = np.maximum(path[:, -1] - cost, 0)
    for t in range(steps - 2, -1, -1):
        cash *= np.exp(-interest * dt)
        now = path[:, t] - cost
        live = now > 0
        if live.sum() > 10:
            x = path[live, t]
            keep_going = np.polyval(np.polyfit(x, cash[live], 3), x)
            cash[live] = np.where(now[live] > keep_going, now[live], cash[live])
    return max(np.exp(-interest * dt) * cash.mean(), worth - cost)
