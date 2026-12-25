"""The technology-sharing game (Section 8.1).

India chooses to partner or go alone. Malaysia chooses to stay open or guard.
"""

from itertools import product

INDIA = ("partner", "alone")
MALAYSIA = ("open", "guard")


def stable_outcomes(payoffs):
    """Outcomes where neither side gains by switching on its own (Nash equilibria)."""
    found = []
    for i, m in product(INDIA, MALAYSIA):
        india, malaysia = payoffs[f"{i}_{m}"]
        other_i = INDIA[1 - INDIA.index(i)]
        other_m = MALAYSIA[1 - MALAYSIA.index(m)]
        if india >= payoffs[f"{other_i}_{m}"][0] and malaysia >= payoffs[f"{i}_{other_m}"][1]:
            found.append(f"{i}_{m}")
    return found


def patience_needed(share, payoffs):
    """How much each side must value the future for cooperation to last.

    `share` is the stake each side holds in the other's payoff. The answer runs from
    0 (cooperation pays even today) to 1. With the paper's payoffs this is
    (1 - 3s) / (2 - 3s), the curve in Figure 11.
    """
    both = payoffs["partner_open"][0]
    cheat, cheated = payoffs["alone_open"]
    neither = payoffs["alone_guard"][0]
    cheat_with_stake = (1 - share) * cheat + share * cheated
    gain = cheat_with_stake - both
    if gain <= 0:
        return 0.0
    return gain / (gain + (both - neither))
