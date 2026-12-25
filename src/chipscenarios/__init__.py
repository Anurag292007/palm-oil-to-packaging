"""India-Malaysia chip and palm oil scenarios to 2040.

Code for the working paper "From Palm Oil to Packaging" (December 2026).
Each module covers one part of the paper:

    scenarios  Sections 9.1-9.6   odds of the eight scenarios
    game       Section 8.1        why shared ownership keeps both sides honest
    plants     Section 10         delays and ramp-up of India's plants
    world      Sections 11.2-11.4 the world chip cycle
    palm       Section 11.4       palm oil prices and volumes
    simulate   Section 11.4       200,000 simulated futures for trade
    risk       Section 11.5       value at risk and stress tests
    options    Section 11.6       the value of waiting
    events     Section 11.7       what investors think
    estimate   Sections 11.2-11.4 parameters measured from public data
    backtest   Section 11.3       tests of the forecasting models
"""

from .config import load_config

__version__ = "1.0.0"
__all__ = ["load_config"]
