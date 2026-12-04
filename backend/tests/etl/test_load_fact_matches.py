"""
test_load_fact_matches.py — Tests of the load fact matches (etl).
"""
from datetime import date
import numpy as np
import pandas as pd
import pytest
from load_fact_matches import (
    COLUMNS, INSERT_SQL, MEASURES, build_fact_record, build_fact_records, has_all_ids, load_batches,
    parse_match_date, safe_float, safe_int, safe_str,
)

DIMENSION_MAPS = {
    'date_to_id': {date(2024, 1, 6): 20240106},
    'date_to_season': {date(2024, 1, 6): '2023/24'},
    'season_name_to_id': {'2023/24': 4},
    'division_code_to_id': {'I1': 1},
    'country_code_to_id': {'ITA': 10},
    'team_to_id': {('Inter', 'ITA'): 21, ('Roma', 'ITA'): 22},
}


def build_match(**changes):
    measures = {column: 1 for column, converter in MEASURES.values()}
    return {**measures, 'Division': 'I1', 'MatchDate': '2024-01-06', 'HomeTeam': 'Inter', 'AwayTeam': 'Roma', **changes}


@pytest.mark.parametrize(('convert', 'value', 'expected'), [
    (safe_float, '1.5', 1.5), (safe_float, np.nan, None),
    (safe_int, 2.0, 2), (safe_int, None, 0),
    (safe_str, 'H', 'H'), (safe_str, np.nan, None),
])
def test_safe_conversions(convert, value, expected):
    result = convert(value)

    assert result == expected


@pytest.mark.parametrize(('dimension_ids', 'expected'), [((1, 2), True), ((1, None), False), ((0, 1), True)])
def test_has_all_ids_accepts_zero_but_not_none(dimension_ids, expected):
    result = has_all_ids(dimension_ids)

    assert result is expected


@pytest.mark.parametrize(('match_date', 'expected'), [('2024-01-06', date(2024, 1, 6)), ('not a date', None), (None, None)])
def test_parse_match_date(match_date, expected):
    result = parse_match_date({'MatchDate': match_date})

    assert result == expected


def test_fact_record_starts_with_the_dimension_ids():
    record = build_fact_record(build_match(), DIMENSION_MAPS)

    result = (
        record[:6],
        len(record),
    )
    expected = (
        (20240106, 21, 22, 1, 4, 10),
        len(COLUMNS),
    )

    assert result == expected


def test_insert_statement_has_one_placeholder_for_each_column():
    result = INSERT_SQL.count('%s')
    expected = len(COLUMNS)

    assert result == expected


@pytest.mark.parametrize('changes', [
    {'HomeTeam': 'Unknown'}, {'AwayTeam': 'Unknown'}, {'Division': 'E0'}, {'MatchDate': 'bad'}, {'MatchDate': '2024-07-15'},
])
def test_match_without_a_dimension_is_skipped(changes):
    result = build_fact_record(build_match(**changes), DIMENSION_MAPS)
    expected = None

    assert result is expected


def test_build_fact_records_keeps_only_complete_matches():
    matches = pd.DataFrame([build_match(), build_match(HomeTeam='Unknown')])

    result = len(build_fact_records(matches, DIMENSION_MAPS))
    expected = 1

    assert result == expected


def test_load_batches_returns_the_number_of_inserted_matches(connection, cursor):
    matches = pd.DataFrame([build_match(), build_match(HomeTeam='Unknown'), build_match()])

    result = (
        load_batches(connection, cursor, matches, DIMENSION_MAPS),
        connection.commit_count,
    )
    expected = (
        2,
        1,
    )

    assert result == expected


def test_load_batches_inserts_nothing_when_every_match_is_incomplete(connection, cursor):
    matches = pd.DataFrame([build_match(HomeTeam='Unknown')])

    result = (
        load_batches(connection, cursor, matches, DIMENSION_MAPS),
        cursor.executed,
    )
    expected = (
        0,
        [],
    )

    assert result == expected
