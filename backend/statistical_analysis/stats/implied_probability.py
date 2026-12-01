"""
implied_probability.py — Implied probability from bookmaker odds.
"""
import pandas as pd
import numpy as np
from common.constants import AVG_ODDS_COLS


def implied_probabilities(df):
    """Return 1/odd for each average odds column.

    Args:
        df: Matches.
    """
    return pd.DataFrame({
        f'Implied_{col}': 1 / df[col].replace(0, np.nan)
        for col in AVG_ODDS_COLS
    })


def odds_implied_probability(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates implied probability from bookmaker odds (1/odd).
    Returns DataFrame with mean implied probability and bookmaker margin.

    Args:
        df: Matches.
    """
    implied = implied_probabilities(df)
    implied['Total_Margin'] = implied.sum(axis=1)
    return implied.mean().to_frame('Mean Implied Prob')
