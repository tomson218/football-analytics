"""
test_dim_date.py — Tests of the dim date (etl).
"""
from datetime import date
import pytest
from dim_date import build_date_record, is_weekday, is_weekend, to_date_id, to_quarter

MONDAY, FRIDAY, SATURDAY, SUNDAY = date(2024, 1, 1), date(2024, 1, 5), date(2024, 1, 6), date(2024, 1, 7)


def test_to_date_id_is_the_date_without_separators():
    result = to_date_id(date(2024, 3, 5))
    expected = 20240305

    assert result == expected


@pytest.mark.parametrize(('month', 'expected'), [(1, 1), (3, 1), (4, 2), (6, 2), (7, 3), (9, 3), (10, 4), (12, 4)])
def test_to_quarter(month, expected):
    result = to_quarter(date(2024, month, 1))

    assert result == expected


@pytest.mark.parametrize(('day', 'expected'), [(MONDAY, False), (FRIDAY, False), (SATURDAY, True), (SUNDAY, True)])
def test_a_day_is_either_weekend_or_weekday(day, expected):
    result = (is_weekend(day), not is_weekday(day))

    assert result == (expected, expected)


def test_build_date_record():
    result = build_date_record(SATURDAY, '2023/24')
    expected = (
        20240106, SATURDAY, 2024, 1, 1, 6, 5, 'Saturday', 'January', '2023/24', 1, 0
    )

    assert result == expected
