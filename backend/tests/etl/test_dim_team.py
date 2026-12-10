"""
test_dim_team.py — Tests of the dim team (etl).
"""
import numpy as np
import pandas as pd
from dim_team import load_dim_team, register_team

ELO_RATINGS = pd.DataFrame({
    'date': ['2024-02-01', '2024-01-01', '2024-01-01', '2024-01-01'],
    'club': ['Ajax', 'Ajax', None, 'Inter'],
    'country': ['NED', 'NED', 'NED', 'ITA'],
    'elo': [1750.0, 1600.0, 1500.0, np.nan],
})
MATCHES = pd.DataFrame({'Division': ['I1', 'SP1'], 'HomeTeam': ['Inter', None], 'AwayTeam': ['Roma', 'Betis']})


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


def test_load_dim_team_registers_teams_of_the_ratings_and_the_matches(connection, cursor):
    result = load_dim_team(connection, cursor, ELO_RATINGS, MATCHES)
    expected = {('Ajax', 'NED'): 1, ('Inter', 'ITA'): 2, ('Roma', 'ITA'): 3, ('Betis', 'ESP'): 4}

    assert result == expected


def test_load_dim_team_saves_only_the_latest_known_rating(connection, cursor):
    load_dim_team(connection, cursor, ELO_RATINGS, MATCHES)

    result = [parameters for statement, parameters in cursor.executed if statement.strip().startswith('UPDATE')]
    expected = [(1750.0, 1)]

    assert result == expected
