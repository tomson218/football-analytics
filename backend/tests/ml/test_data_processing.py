"""
test_data_processing.py — Tests of the data processing (ml).
"""
import pandas as pd
import pytest
from data_processing import build_target, check_columns
from common.constants import FEATURE_COLUMNS_BASE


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


def test_check_columns_names_the_missing_column():
    matches = pd.DataFrame(columns=[column for column in FEATURE_COLUMNS_BASE if column != 'OddHome'])

    with pytest.raises(ValueError, match='OddHome'):
        check_columns(matches)


def test_check_columns_accepts_complete_data():
    check_columns(pd.DataFrame(columns=FEATURE_COLUMNS_BASE))
