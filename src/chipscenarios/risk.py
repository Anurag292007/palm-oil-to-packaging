"""How bad could a bad year be? (Section 11.5)"""

import numpy as np


def value_at_risk(start, outcomes, level=0.05):
    """Loss in the worst year out of twenty, and the average loss beyond that point."""
    cut = np.quantile(outcomes, level)
    return start - cut, start - outcomes[outcomes <= cut].mean()


def bad_2027(cfg, futures):
    """Table 12, in US$ billion: today's sales, value at risk, expected shortfall."""
    tr = cfg["trade"]
    chips = np.exp(futures.chips_log[:, futures.column(2027)])
    palm = np.exp(futures.palm_log[:, futures.column(2027)])
    rows = {
        "Chips and computers": (tr["chips_and_computers_2026"], chips),
        "Palm oil": (tr["palm_oil_2026"], palm),
        "Both together": (tr["chips_and_computers_2026"] + tr["palm_oil_2026"], chips + palm),
    }
    return {name: (start, *value_at_risk(start, out)) for name, (start, out) in rows.items()}


def stress_tests(cfg, world_fall=0.32, palm_fall=0.46):
    """Table 13: five things that could go wrong, as a change in yearly sales (US$ billion)."""
    tr = cfg["trade"]
    chips, finished, palm = tr["chips_and_computers_2026"], tr["finished_chips_2026"], tr["palm_oil_2026"]
    slump = chips * ((1 - world_fall) ** tr["beta"] - 1)
    dispute = -palm_fall * palm
    return {
        "The chip slump of 2001": slump,
        "The palm oil dispute of 2020": dispute,
        "Both in the same year": slump + dispute,
        "US licence rule stretched to all computers": -(chips - finished),
        "Indian plants replace half of the chips": -finished / 2,
    }
