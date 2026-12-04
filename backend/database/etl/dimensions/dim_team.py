"""
dim_team.py — Load dim_team from raw_eloRatings + raw_Matches.
"""
from functools import partial
import pandas as pd
from common.constants import CURRENT_RECORD, DEFAULT_COUNTRY, DIVISION_TO_COUNTRY

INSERT_SQL = f"""
            INSERT INTO dim_team (name, country_code, country_name, record_type, valid_from)
            VALUES (%s, %s, %s, '{CURRENT_RECORD}', CURDATE())
            ON DUPLICATE KEY UPDATE team_id = LAST_INSERT_ID(team_id)
        """
UPDATE_ELO_SQL = """
            UPDATE dim_team AS t SET t.current_elo = %s WHERE t.team_id = %s
        """


def has_club(elo_row):
    """Tell whether an Elo row has a club name.

    Args:
        elo_row: Row of the Elo ratings.
    """
    return pd.notna(elo_row['club'])


def has_country(elo_row):
    """Tell whether an Elo row has a country.

    Args:
        elo_row: Row of the Elo ratings.
    """
    return pd.notna(elo_row['country'])


def has_elo(elo_row):
    """Tell whether an Elo row has a rating.

    Args:
        elo_row: Row of the Elo ratings.
    """
    return pd.notna(elo_row['elo'])


def is_team(elo_row):
    """Tell whether an Elo row identifies a team (club and country).

    Args:
        elo_row: Row of the Elo ratings.
    """
    return has_club(elo_row) and has_country(elo_row)


def is_rated_team(elo_row):
    """Tell whether an Elo row identifies a team and has a rating.

    Args:
        elo_row: Row of the Elo ratings.
    """
    return is_team(elo_row) and has_elo(elo_row)


def insert_team(cursor, team_name, country_code):
    """Insert a team and return its id (also when it already exists).

    Args:
        cursor: MySQL cursor.
        team_name: Name of the team.
        country_code: Three-letter country code.
    """
    cursor.execute(INSERT_SQL, (team_name, country_code, country_code))
    return cursor.lastrowid


def register_team(cursor, team_ids, team_name, country_code):
    """Insert a team on its first use and remember its id.

    Args:
        cursor: MySQL cursor.
        team_ids: Map of (team name, country code) to team ids.
        team_name: Name of the team.
        country_code: Three-letter country code.
    """
    team = (team_name, country_code)
    if team in team_ids:
        return
    team_ids[team] = insert_team(cursor, team_name, country_code)


def register_elo_teams(elo_ratings, register):
    """Register every team found in the Elo ratings.

    Args:
        elo_ratings: Elo ratings.
        register: Function that registers a team by name and country code.
    """
    for elo_row in elo_ratings.to_dict('records'):
        if is_team(elo_row):
            register(elo_row['club'], elo_row['country'])


def register_match_teams(matches, register):
    """Register the home and away team of every match.

    Args:
        matches: Matches.
        register: Function that registers a team by name and country code.
    """
    for match in matches.to_dict('records'):
        country_code = DIVISION_TO_COUNTRY.get(match['Division'], DEFAULT_COUNTRY)
        for team_name in (match['HomeTeam'], match['AwayTeam']):
            if pd.notna(team_name):
                register(team_name, country_code)


def latest_elo_rows(elo_ratings):
    """Return the most recent Elo row of each club.

    Args:
        elo_ratings: Elo ratings.
    """
    return elo_ratings.sort_values('date').drop_duplicates(subset=['club', 'country'], keep='last')


def latest_elo_by_team_id(elo_ratings, team_ids):
    """Map each registered team's id to its latest Elo rating.

    Args:
        elo_ratings: Elo ratings.
        team_ids: Map of (team name, country code) to team ids.
    """
    return {
        team_ids[(elo_row['club'], elo_row['country'])]: float(elo_row['elo'])
        for elo_row in latest_elo_rows(elo_ratings).to_dict('records')
        if is_rated_team(elo_row)
    }


def update_current_elo(cursor, elo_by_id):
    """Save the latest Elo rating of each team.

    Args:
        cursor: MySQL cursor.
        elo_by_id: Map of team ids to Elo ratings.
    """
    for team_id, elo in elo_by_id.items():
        cursor.execute(UPDATE_ELO_SQL, (elo, team_id))


def load_dim_team(connection, cursor, elo_ratings, matches):
    """STEP 7: Load dim_team from raw_eloRatings + raw_Matches.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        elo_ratings: Elo ratings.
        matches: Matches.
    """
    print('7. Loading dim_team...')
    team_ids = {}
    register = partial(register_team, cursor, team_ids)
    register_elo_teams(elo_ratings, register)
    register_match_teams(matches, register)
    connection.commit()

    update_current_elo(cursor, latest_elo_by_team_id(elo_ratings, team_ids))
    connection.commit()
    print(f'   Loaded {len(team_ids)} teams.')
    return team_ids
