"""
test_dim_team.py — Tests of the dim team (etl).
"""
import numpy as np
import pandas as pd
import pytest
from dim_team import is_rated_team, is_team, latest_elo_by_team_id, register_match_teams, register_team


@pytest.mark.parametrize(('club', 'country', 'expected'), [
    ('Ajax', 'NED', True), (None, 'NED', False), ('Ajax', np.nan, False), (None, None, False),
])
def test_is_team_needs_a_club_and_a_country(club, country, expected):
    result = is_team({'club': club, 'country': country})

    assert result is expected


@pytest.mark.parametrize(('elo', 'expected'), [(1700.0, True), (np.nan, False)])
def test_is_rated_team_also_needs_a_rating(elo, expected):
    result = is_rated_team({'club': 'Ajax', 'country': 'NED', 'elo': elo})

    assert result is expected


def test_register_team_inserts_each_team_once(cursor):
    team_ids = {}

    for country_code in ('NED', 'NED', 'GER'):
        register_team(cursor, team_ids, 'Ajax', country_code)

    result = (
        team_ids,
        len(cursor.executed),
    )
    expected = (
        {('Ajax', 'NED'): 1, ('Ajax', 'GER'): 2},
        2,
    )

    assert result == expected


def test_register_match_teams_uses_the_country_of_the_league_and_skips_missing_names():
    registered = []
    matches = pd.DataFrame({'Division': ['I1', 'SP1'], 'HomeTeam': ['Inter', None], 'AwayTeam': ['Roma', 'Betis']})

    register_match_teams(matches, lambda team_name, country_code: registered.append((team_name, country_code)))

    result = registered
    expected = [('Inter', 'ITA'), ('Roma', 'ITA'), ('Betis', 'ESP')]

    assert result == expected


def test_latest_elo_by_team_id_keeps_the_most_recent_rating():
    elo_ratings = pd.DataFrame({
        'date': ['2024-02-01', '2024-01-01'],
        'club': ['Ajax', 'Ajax'],
        'country': ['NED', 'NED'],
        'elo': [1750.0, 1600.0],
    })

    result = latest_elo_by_team_id(elo_ratings, {('Ajax', 'NED'): 7})
    expected = {7: 1750.0}

    assert result == expected
