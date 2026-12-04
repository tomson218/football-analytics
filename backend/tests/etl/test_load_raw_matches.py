"""
test_load_raw_matches.py — Tests of the load raw matches (etl).
"""
import numpy as np
import pandas as pd
from common.constants import END_DATE, START_DATE
from load_raw_matches import is_in_date_range, is_top_league, to_sql_rows


def test_is_top_league_rejects_other_leagues():
    matches = pd.DataFrame({'Division': ['I1', 'E0', 'SP1']})

    result = is_top_league(matches).tolist()
    expected = [True, False, True]

    assert result == expected


def test_is_in_date_range_includes_both_ends():
    matches = pd.DataFrame({'MatchDate': [START_DATE, END_DATE, '2020-07-31', '2025-07-01']})

    result = is_in_date_range(matches).tolist()
    expected = [True, True, False, False]

    assert result == expected


def test_to_sql_rows_replaces_missing_values_with_none():
    rows = to_sql_rows(pd.DataFrame({'team': ['Ajax', None], 'odds': [1.5, np.nan]}))

    result = rows
    expected = [['Ajax', 1.5], [None, None]]

    assert result == expected
