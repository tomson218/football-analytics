"""
test_views.py — Tests of the views (database).
"""
import re
import pytest
from common.constants import FEATURE_COLUMNS_BASE
from views import VIEWS


def view_name(create_statement):
    return re.search(r'VIEW (\w+) AS', create_statement).group(1)


VIEWS_BY_NAME = {view_name(create_statement): create_statement for create_statement in VIEWS}


def test_every_view_is_created():
    result = set(VIEWS_BY_NAME)
    expected = {'v_matches_enriched', 'v_matches_ml', 'v_elo_timeseries', 'v_data_stats'}

    assert result == expected


def test_ml_view_keeps_the_row_order_the_models_were_trained_on():
    result = VIEWS_BY_NAME['v_matches_ml'].strip().endswith('ORDER BY dv.division_code, f.match_id')
    expected = True

    assert result is expected


@pytest.mark.parametrize('column', [*FEATURE_COLUMNS_BASE, 'FTResult', 'MatchDate'])
def test_ml_view_returns_every_column_the_models_need(column):
    result = bool(re.search(rf'AS {column}\b', VIEWS_BY_NAME['v_matches_ml']))
    expected = True

    assert result is expected


@pytest.mark.parametrize('name', VIEWS_BY_NAME)
def test_every_table_has_an_alias(name):
    references = re.findall(r'\b(?:FROM|JOIN) \w+(.*)', VIEWS_BY_NAME[name])

    result = (
        bool(references),
        all(re.match(r' AS \w+', reference) for reference in references),
    )
    expected = (
        True,
        True,
    )

    assert result == expected
