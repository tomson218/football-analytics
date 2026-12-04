"""
load_dimensions.py — Main orchestrator for loading all 5 dimension tables.
"""
from dim_country import load_dim_country
from dim_division import load_dim_division
from dim_team import load_dim_team
from dim_season import load_dim_season
from dim_date import load_dim_date


def load_dimensions(connection, cursor, matches, elo_ratings):
    """Load all 5 dimensions and return their id maps.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        matches: Matches.
        elo_ratings: Elo ratings.
    """
    country_code_to_id = load_dim_country(connection, cursor, elo_ratings)
    division_code_to_id = load_dim_division(connection, cursor, matches)
    team_to_id = load_dim_team(connection, cursor, elo_ratings, matches)
    season_name_to_id, date_to_season = load_dim_season(connection, cursor, matches)
    date_to_id = load_dim_date(connection, cursor, matches, date_to_season)
    return {
        'country_code_to_id': country_code_to_id,
        'division_code_to_id': division_code_to_id,
        'team_to_id': team_to_id,
        'season_name_to_id': season_name_to_id,
        'date_to_season': date_to_season,
        'date_to_id': date_to_id,
    }
