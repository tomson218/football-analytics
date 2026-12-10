"""
test_dim_division.py — Tests of the dim division (etl).
"""
from dim_division import build_division_record


def test_build_division_record_stores_the_country_in_the_dimension():
    result = build_division_record('I1')
    expected = ('I1', 'Division I1', 'ITA', 'ITA')

    assert result == expected
