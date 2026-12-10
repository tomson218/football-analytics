"""
match_dates.py — Date helpers shared by dim_season and dim_date.
"""
import pandas as pd
from datetime import timedelta


def match_date_range(matches):
    """Return the first and last match date."""
    match_dates = pd.to_datetime(matches['MatchDate'], errors='coerce').dropna()
    return match_dates.min().date(), match_dates.max().date()


def each_day(first_day, last_day):
    """Yield every date from `first_day` to `last_day`, inclusive."""
    for days_passed in range((last_day - first_day).days + 1):
        yield first_day + timedelta(days=days_passed)
