"""Scenario odds (Section 9 and Appendix B)."""

import numpy as np


def long_term_odds(short_odds, links):
    """Law of total probability: P(L) = sum over S of P(S) x P(L given S)."""
    return np.asarray(short_odds) @ np.asarray(links)


def joint_odds(short_odds, links):
    """Chance of each pair of short-term and long-term scenarios (Figure 15)."""
    return np.asarray(short_odds)[:, None] * np.asarray(links)


def set_one(odds, position, value):
    """Change one probability and shrink or stretch the rest in proportion."""
    odds = np.array(odds, dtype=float)
    new = odds * (1 - value) / (1 - odds[position])
    new[position] = value
    return new


def set_link(links, short, long, value):
    """Change one link, keeping the rest of that row in proportion."""
    links = np.array(links, dtype=float)
    links[short] = set_one(links[short], long, value)
    return links


def redraw_odds(short_odds, links, concentration, draws=100_000, seed=0):
    """Treat the odds as uncertain and draw many alternative sets (Dirichlet).

    A high concentration means the author's odds are held firmly.
    Returns an array of long-term odds, one row for each draw.
    """
    rng = np.random.default_rng(seed)
    short = rng.dirichlet(concentration * np.asarray(short_odds), draws)
    out = np.zeros((draws, 4))
    for s, row in enumerate(links):
        out += short[:, [s]] * rng.dirichlet(concentration * np.asarray(row), draws)
    return out


def draw_paths(short_odds, links, n, rng):
    """Pick a short-term scenario for each path, then a long-term one given the first."""
    u = rng.random((n, 2))
    short = np.searchsorted(np.cumsum(short_odds)[:-1], u[:, 0], side="right")
    steps = np.cumsum(links, axis=1)[:, :-1]
    long = (u[:, [1]] >= steps[short]).sum(axis=1)
    return short, long
