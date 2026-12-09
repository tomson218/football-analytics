"""
test_dim_date.py — Tests of the dim date (etl).
"""
from datetime import date
import pytest
from dim_date import build_date_record

SATURDAY = date(2024, 1, 6)


def test_build_date_record():
    result = build_date_record(SATURDAY, '2023/24')
    expected = (
        20240106, SATURDAY, 2024, 1, 1, 6, 5, 'Saturday', 'January', '2023/24', 1, 0
    )

    assert result == expected


@pytest.mark.parametrize(('month', 'expected'), [(1, 1), (3, 1), (4, 2), (6, 2), (7, 3), (9, 3), (10, 4), (12, 4)])
def test_quarter(month, expected):
    result = build_date_record(date(2024, month, 1), None)[3]

    assert result == expected


@pytest.mark.parametrize(('day', 'expected'), [
    (date(2024, 1, 1), (0, 1)), (date(2024, 1, 5), (0, 1)), (date(2024, 1, 6), (1, 0)), (date(2024, 1, 7), (1, 0)),
])
def test_a_day_is_either_weekend_or_weekday(day, expected):
    result = build_date_record(day, None)[-2:]

    assert result == expected
