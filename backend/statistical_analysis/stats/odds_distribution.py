"""
odds_distribution.py — Bookmaker odds distribution statistics.
"""
import pandas as pd
from common.constants import ODDS_1X2_COLUMNS


def odds_distribution(matches: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates bookmaker odds distribution:
    OddHome, OddDraw, OddAway, MaxHome, MaxDraw, MaxAway.
    Returns DataFrame with min, max, mean, median and std.

    Args:
        matches: Matches.
    """
    odds = matches[ODDS_1X2_COLUMNS]
    return pd.DataFrame({
        'Minimum': odds.min(),
        'Maximum': odds.max(),
        'Mean': odds.mean(),
        'Median': odds.median(),
        'Std': odds.std(),
    })
