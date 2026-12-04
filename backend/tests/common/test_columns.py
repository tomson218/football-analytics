"""
test_columns.py — Tests of the columns (common).
"""
import pandas as pd
from common.columns import convert_to_int, convert_to_numeric


def test_convert_to_numeric_turns_text_into_missing_values():
    table = pd.DataFrame({'goals': ['2', 'unknown', None]})

    convert_to_numeric(table, ['goals'])

    result = (
        table['goals'][0],
        table['goals'].isna().tolist(),
    )
    expected = (
        2,
        [False, True, True],
    )

    assert result == expected


def test_convert_to_int_changes_only_the_given_columns():
    table = pd.DataFrame({'goals': [2.0, 3.0], 'odds': [1.5, 2.5]})

    convert_to_int(table, ['goals'])

    result = (
        table['goals'].tolist(),
        bool(pd.api.types.is_integer_dtype(table['goals'])),
        bool(pd.api.types.is_float_dtype(table['odds'])),
    )
    expected = (
        [2, 3],
        True,
        True,
    )

    assert result == expected
