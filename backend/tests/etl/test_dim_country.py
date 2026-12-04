"""
test_dim_country.py — Tests of the dim country (etl).
"""
import pandas as pd
from common.constants import DIVISION_TO_COUNTRY
from dim_country import list_countries, load_dim_country


def test_list_countries_has_no_duplicates_and_includes_every_league():
    countries = list_countries(pd.DataFrame({'country': ['POL', 'ENG', 'POL', None]}))

    result = (
        len(countries),
        {'POL', 'ENG', *DIVISION_TO_COUNTRY.values()},
    )
    expected = (
        len(set(countries)),
        set(countries),
    )

    assert result == expected


def test_load_dim_country_returns_the_ids_by_code(connection, cursor):
    cursor.rows_to_return = [(1, 'POL'), (2, 'ENG')]

    result = (
        load_dim_country(connection, cursor, pd.DataFrame({'country': ['POL']})),
        connection.commit_count,
    )
    expected = (
        {'POL': 1, 'ENG': 2},
        1,
    )

    assert result == expected
