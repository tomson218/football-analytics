"""
test_match_dates.py — Tests of the match dates (etl).
"""
from datetime import date
import pandas as pd
from match_dates import each_day, match_date_range


def test_each_day_includes_both_ends():
    result = list(each_day(date(2024, 2, 28), date(2024, 3, 1)))
    expected = [date(2024, 2, 28), date(2024, 2, 29), date(2024, 3, 1)]

    assert result == expected


def test_each_day_of_a_single_day():
    result = list(each_day(date(2024, 1, 1), date(2024, 1, 1)))
    expected = [date(2024, 1, 1)]

    assert result == expected


def test_match_date_range_ignores_missing_dates():
    matches = pd.DataFrame({'MatchDate': ['2024-03-02', None, '2024-01-05']})

    result = match_date_range(matches)
    expected = (date(2024, 1, 5), date(2024, 3, 2))

    assert result == expected
