"""
load_dimensions.py — Main orchestrator for loading all 5 dimension tables.
"""
from dim_country import load_dim_country
from dim_division import load_dim_division
from dim_team import load_dim_team
from dim_season import load_dim_season
from dim_date import load_dim_date


def load_dimensions(cnx, cursor, df_matches, df_elo):
    """Load all 5 dimensions and return their id maps.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        df_matches: Matches.
        df_elo: Elo ratings.
    """
    country_code_to_id = load_dim_country(cnx, cursor, df_elo)
    division_code_to_id = load_dim_division(cnx, cursor, df_matches)
    team_to_id = load_dim_team(cnx, cursor, df_elo, df_matches)
    season_name_to_id, date_to_season = load_dim_season(cnx, cursor, df_matches)
    date_to_id = load_dim_date(cnx, cursor, df_matches, date_to_season)
    return {
        'country_code_to_id': country_code_to_id,
        'division_code_to_id': division_code_to_id,
        'team_to_id': team_to_id,
        'season_name_to_id': season_name_to_id,
        'date_to_season': date_to_season,
        'date_to_id': date_to_id,
    }
