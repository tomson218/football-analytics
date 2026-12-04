"""
implied_probability.py — Implied probability from bookmaker odds.
"""
import pandas as pd
import numpy as np
from common.constants import AVG_ODDS_COLUMNS


def implied_probabilities(matches):
    """Return 1/odd for each average odds column.

    Args:
        matches: Matches.
    """
    return pd.DataFrame({
        f'Implied_{column}': 1 / matches[column].replace(0, np.nan)
        for column in AVG_ODDS_COLUMNS
    })


def odds_implied_probability(matches: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates implied probability from bookmaker odds (1/odd).
    Returns DataFrame with mean implied probability and bookmaker margin.

    Args:
        matches: Matches.
    """
    probabilities = implied_probabilities(matches)
    probabilities['Total_Margin'] = probabilities.sum(axis=1)
    return probabilities.mean().to_frame('Mean Implied Prob')
