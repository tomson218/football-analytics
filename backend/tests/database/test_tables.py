"""
test_tables.py — Tests of the tables (database).
"""
import re
import pytest
from common.constants import COUNTRY_CODES, DIMENSION_TABLES, FACT_TABLES, RAW_TABLES
from load_fact_matches import COLUMNS
from tables import TABLES


def table_name(create_statement):
    return re.search(r'CREATE TABLE IF NOT EXISTS (\w+)', create_statement).group(1)


TABLES_BY_NAME = {table_name(create_statement): create_statement for create_statement in TABLES}


def test_every_known_table_is_created():
    result = set(TABLES_BY_NAME)
    expected = {*RAW_TABLES, *DIMENSION_TABLES, *FACT_TABLES}

    assert result == expected


def test_fact_table_is_created_after_the_dimensions_it_references():
    result = list(TABLES_BY_NAME)[-1]
    expected = 'fact_matches'

    assert result == expected


@pytest.mark.parametrize('name', DIMENSION_TABLES + RAW_TABLES)
def test_star_schema_has_no_foreign_keys_outside_the_fact_table(name):
    result = 'FOREIGN KEY' in TABLES_BY_NAME[name]
    expected = False

    assert result is expected


@pytest.mark.parametrize('name', DIMENSION_TABLES)
def test_every_dimension_is_linked_to_the_fact_table(name):
    result = f'REFERENCES {name}(' in TABLES_BY_NAME['fact_matches']
    expected = True

    assert result is expected


@pytest.mark.parametrize('column', COLUMNS)
def test_every_loaded_column_exists_in_the_fact_table(column):
    result = bool(re.search(rf'^    {column} +[A-Z]', TABLES_BY_NAME['fact_matches'], re.M))
    expected = True

    assert result is expected


@pytest.mark.parametrize('name', TABLES_BY_NAME)
def test_no_column_is_named_key(name):
    result = bool(re.search(r'^    \w+_key\b', TABLES_BY_NAME[name], re.M))
    expected = False

    assert result is expected


@pytest.mark.parametrize('name', TABLES_BY_NAME)
def test_no_constraint_is_hidden_in_a_comment(name):
    code_without_comments = re.sub(r'--.*', '', TABLES_BY_NAME[name])

    result = code_without_comments.count('CHECK (')
    expected = TABLES_BY_NAME[name].count('CHECK (')

    assert result == expected


@pytest.mark.parametrize(('name', 'condition'), [
    ('fact_matches', "ft_result COLLATE utf8mb4_bin IN ('H', 'D', 'A')"),
    ('fact_matches', "ht_result COLLATE utf8mb4_bin IN ('H', 'D', 'A')"),
    ('fact_matches', 'form3_home BETWEEN 0 AND 9'),
    ('fact_matches', 'form5_away BETWEEN 0 AND 15'),
    ('dim_date', 'month BETWEEN 1 AND 12'),
    ('dim_date', 'day BETWEEN 1 AND 31'),
    ('dim_date', 'quarter BETWEEN 1 AND 4'),
    ('dim_date', 'day_of_week BETWEEN 0 AND 6'),
])
def test_check_constraints(name, condition):
    result = f'CHECK ({condition})' in TABLES_BY_NAME[name]
    expected = True

    assert result is expected


@pytest.mark.parametrize('name', ['dim_country', 'dim_division', 'dim_team'])
@pytest.mark.parametrize('country_code', COUNTRY_CODES)
def test_every_country_is_allowed(name, country_code):
    result = f"'{country_code}'" in TABLES_BY_NAME[name]
    expected = True

    assert result is expected
