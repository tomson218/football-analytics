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


def has_club(row):
    """Tell whether an Elo row has a club name.

    Args:
        row: Row of the Elo ratings.
    """
    return pd.notna(row['club'])


def has_country(row):
    """Tell whether an Elo row has a country.

    Args:
        row: Row of the Elo ratings.
    """
    return pd.notna(row['country'])


def has_elo(row):
    """Tell whether an Elo row has a rating.

    Args:
        row: Row of the Elo ratings.
    """
    return pd.notna(row['elo'])


def is_team(row):
    """Tell whether an Elo row identifies a team (club and country).

    Args:
        row: Row of the Elo ratings.
    """
    return has_club(row) and has_country(row)


def is_rated_team(row):
    """Tell whether an Elo row identifies a team and has a rating.

    Args:
        row: Row of the Elo ratings.
    """
    return is_team(row) and has_elo(row)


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


def register_elo_teams(df_elo, register):
    """Register every team found in the Elo ratings.

    Args:
        df_elo: Elo ratings.
        register: Function that registers a team by name and country code.
    """
    for _, row in df_elo.iterrows():
        if is_team(row):
            register(row['club'], row['country'])


def register_match_teams(df_matches, register):
    """Register the home and away team of every match.

    Args:
        df_matches: Matches.
        register: Function that registers a team by name and country code.
    """
    for _, row in df_matches.iterrows():
        country_code = DIVISION_TO_COUNTRY.get(row['Division'], DEFAULT_COUNTRY)
        for team_name in (row['HomeTeam'], row['AwayTeam']):
            if pd.notna(team_name):
                register(team_name, country_code)


def latest_elo_rows(df_elo):
    """Return the most recent Elo row of each club.

    Args:
        df_elo: Elo ratings.
    """
    return df_elo.sort_values('date').drop_duplicates(subset=['club', 'country'], keep='last')


def latest_elo_by_team_id(df_elo, team_ids):
    """Map each registered team's id to its latest Elo rating.

    Args:
        df_elo: Elo ratings.
        team_ids: Map of (team name, country code) to team ids.
    """
    return {
        team_ids[(row['club'], row['country'])]: float(row['elo'])
        for _, row in latest_elo_rows(df_elo).iterrows()
        if is_rated_team(row)
    }


def update_current_elo(cursor, elo_by_id):
    """Save the latest Elo rating of each team.

    Args:
        cursor: MySQL cursor.
        elo_by_id: Map of team ids to Elo ratings.
    """
    for team_id, elo in elo_by_id.items():
        cursor.execute(UPDATE_ELO_SQL, (elo, team_id))


def load_dim_team(cnx, cursor, df_elo, df_matches):
    """STEP 7: Load dim_team from raw_eloRatings + raw_Matches.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        df_elo: Elo ratings.
        df_matches: Matches.
    """
    print('7. Loading dim_team...')
    team_ids = {}
    register = partial(register_team, cursor, team_ids)
    register_elo_teams(df_elo, register)
    register_match_teams(df_matches, register)
    cnx.commit()

    update_current_elo(cursor, latest_elo_by_team_id(df_elo, team_ids))
    cnx.commit()
    print(f'   Loaded {len(team_ids)} teams.')
    return team_ids
