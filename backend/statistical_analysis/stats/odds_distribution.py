"""
odds_distribution.py — Distribution of the 1X2 bookmaker odds.
"""
import pandas as pd
from common.constants import ODDS_1X2_COLUMNS


def odds_distribution(matches: pd.DataFrame) -> pd.DataFrame:
    """Min, max, mean, median and std of OddHome, OddDraw, OddAway, MaxHome, MaxDraw and MaxAway."""
    odds = matches[ODDS_1X2_COLUMNS]
    return pd.DataFrame({
        'Minimum': odds.min(),
        'Maximum': odds.max(),
        'Mean': odds.mean(),
        'Median': odds.median(),
        'Std': odds.std(),
    })
