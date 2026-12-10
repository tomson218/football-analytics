"""
test_load_raw_matches.py — Tests of the load raw matches (etl).
"""
import numpy as np
import pandas as pd
from common.constants import END_DATE, START_DATE
from load_raw_matches import filter_matches, to_sql_rows


def test_filter_matches_keeps_top_leagues_in_the_date_range_including_both_ends():
    matches = pd.DataFrame({
        'Division': ['I1', 'SP1', 'E0', 'I1', 'I1'],
        'MatchDate': [START_DATE, END_DATE, START_DATE, '2020-07-31', '2025-07-01'],
    })

    result = filter_matches(matches).index.tolist()
    expected = [0, 1]

    assert result == expected


def test_to_sql_rows_replaces_missing_values_with_none():
    rows = to_sql_rows(pd.DataFrame({'team': ['Ajax', None], 'odds': [1.5, np.nan]}))

    result = rows
    expected = [['Ajax', 1.5], [None, None]]

    assert result == expected
