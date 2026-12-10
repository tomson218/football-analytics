"""
implied_probability.py — Probability implied by the bookmaker odds (1 / odds).
"""
import numpy as np
import pandas as pd
from common.constants import AVG_ODDS_COLUMNS


def odds_implied_probability(matches: pd.DataFrame) -> pd.DataFrame:
    """
    Mean implied probability (1 / odds) of a home win, a draw and an away win.
    Total_Margin is the sum of the three, so anything above 1 is the bookmaker's margin.
    """
    probabilities = pd.DataFrame()
    for column in AVG_ODDS_COLUMNS:
        # odds of 0 would give infinity, so they are ignored
        probabilities[f'Implied_{column}'] = 1 / matches[column].replace(0, np.nan)
    probabilities['Total_Margin'] = probabilities.sum(axis=1)
    return probabilities.mean().to_frame('Mean Implied Prob')
