"""
test_sql.py — Tests of the sql (common).
"""
import pytest
from common.sql import to_sql_list, to_sql_literal


@pytest.mark.parametrize(('value', 'expected'), [('H', "'H'"), (7, '7'), (0, '0')])
def test_to_sql_literal_quotes_only_text(value, expected):
    result = to_sql_literal(value)

    assert result == expected


@pytest.mark.parametrize(('values', 'expected'), [
    (['H', 'D', 'A'], "'H', 'D', 'A'"),
    ([0, 1], '0, 1'),
    (['H'], "'H'"),
])
def test_to_sql_list_separates_values_with_commas(values, expected):
    result = to_sql_list(values)

    assert result == expected
