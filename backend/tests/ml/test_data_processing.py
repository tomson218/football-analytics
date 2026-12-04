"""
test_data_processing.py — Tests of the data processing (ml).
"""
import pandas as pd
import pytest
from data_processing import build_target, is_home_unbeaten, require_feature_columns
from common.constants import FEATURE_COLUMNS_BASE


def test_home_team_is_unbeaten_after_a_win_or_a_draw():
    result = is_home_unbeaten(pd.Series(['H', 'D', 'A'])).tolist()
    expected = [True, True, False]

    assert result == expected


def test_build_target_has_a_single_binary_column():
    target = build_target(pd.Series(['H', 'A', 'D'], name='FTResult'))

    result = (
        target.columns.tolist(),
        target['HomeNoLose'].tolist(),
    )
    expected = (
        ['HomeNoLose'],
        [1, 0, 1],
    )

    assert result == expected


def test_require_feature_columns_names_the_missing_column():
    matches = pd.DataFrame(columns=[column for column in FEATURE_COLUMNS_BASE if column != 'OddHome'])

    with pytest.raises(ValueError, match='OddHome'):
        require_feature_columns(matches)


def test_require_feature_columns_accepts_complete_data():
    require_feature_columns(pd.DataFrame(columns=FEATURE_COLUMNS_BASE))
