"""
match_dates.py — Date helpers shared by dim_season and dim_date.
"""
import pandas as pd
from datetime import timedelta


def match_date_range(df_matches):
    """Return the first and last match date.

    Args:
        df_matches: Matches.
    """
    match_dates = pd.to_datetime(df_matches['MatchDate'], errors='coerce').dropna()
    return match_dates.min().date(), match_dates.max().date()


def each_day(start, end):
    """Yield every date from `start` to `end`, inclusive.

    Args:
        start: First date.
        end: Last date.
    """
    for offset in range((end - start).days + 1):
        yield start + timedelta(days=offset)
