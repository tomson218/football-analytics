"""
test_clean.py — Tests of the clean (etl).
"""
import numpy as np
import pandas as pd
import pytest
from common.constants import MATCH_STATS_COLUMNS
from clean import clean_elo, clean_form, clean_match_stats, clean_odds, clean_probabilities


def test_clean_match_stats_fills_missing_values_with_the_rounded_mean():
    matches = pd.DataFrame({column: [1.0, 2.0, 2.0, np.nan] for column in MATCH_STATS_COLUMNS})

    clean_match_stats(matches)

    result = matches['HomeShots'].tolist()
    expected = [1, 2, 2, 2]

    assert result == expected


@pytest.mark.parametrize(('value', 'expected'), [(0.0, 0), (9.0, 9), (np.nan, 5)])
def test_clean_form_keeps_valid_points_and_fills_missing_ones_with_the_rounded_mean(value, expected):
    matches = pd.DataFrame({'Form3Home': [4.0, 6.0, value]})

    clean_form(matches, ['Form3Home'], max_points=9)

    result = matches['Form3Home'].iloc[2]

    assert result == expected


def test_clean_elo_fills_missing_ratings_with_the_mean():
    matches = pd.DataFrame({'HomeElo': [1400.0, np.nan, 1600.0], 'AwayElo': [1500.0, 1500.0, 1500.0]})

    clean_elo(matches)

    result = matches['HomeElo'].tolist()
    expected = [1400.0, 1500.0, 1600.0]

    assert result == expected


def test_clean_form_leaves_only_integers_in_the_allowed_range():
    matches = pd.DataFrame({'Form3Home': [0.0, 9.0, np.nan, 6.0]})

    clean_form(matches, ['Form3Home'], max_points=9)

    result = (
        bool(matches['Form3Home'].between(0, 9).all()),
        bool(pd.api.types.is_integer_dtype(matches['Form3Home'])),
    )
    expected = (
        True,
        True,
    )

    assert result == expected


def test_clean_odds_replaces_odds_below_one_with_the_median():
    odds_columns = ['OddHome', 'OddDraw', 'OddAway', 'MaxHome', 'MaxDraw', 'MaxAway', 'Over25', 'Under25', 'MaxOver25', 'MaxUnder25']
    matches = pd.DataFrame({column: [2.0, 3.0, 4.0, 0.5] for column in odds_columns})

    clean_odds(matches)

    result = (
        bool((matches[odds_columns] >= 1).all().all()),
        matches['OddHome'].tolist()[:3],
    )
    expected = (
        True,
        [2.0, 3.0, 4.0],
    )

    assert result == expected


def test_clean_probabilities_removes_impossible_values():
    probability_columns = ['C_LTH', 'C_LTA', 'C_VHD', 'C_VAD', 'C_HTB', 'C_PHB']
    matches = pd.DataFrame({column: [0.2, 0.4, 0.6, 1.5, np.nan] for column in probability_columns})

    clean_probabilities(matches)

    result = bool(matches[probability_columns].map(lambda probability: 0 < probability < 1).all().all())
    expected = True

    assert result is expected
