"""
dim_team.py — Load dim_team from raw_eloRatings + raw_Matches.
A team is identified by its name and country code.
"""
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


def register_team(cursor, team_ids, team_name, country_code):
    """Insert the team if we haven't seen it yet and remember its id in team_ids."""
    if (team_name, country_code) in team_ids:
        return
    cursor.execute(INSERT_SQL, (team_name, country_code, country_code))
    team_ids[(team_name, country_code)] = cursor.lastrowid


def load_dim_team(connection, cursor, elo_ratings, matches):
    """STEP 7: Load dim_team. Returns a map (team name, country code) -> team_id."""
    print('7. Loading dim_team...')
    team_ids = {}

    # teams from the Elo ratings (only rows with a club and a country)
    for row in elo_ratings.to_dict('records'):
        if pd.notna(row['club']) and pd.notna(row['country']):
            register_team(cursor, team_ids, row['club'], row['country'])

    # teams from the matches, the country comes from the league
    for match in matches.to_dict('records'):
        country_code = DIVISION_TO_COUNTRY.get(match['Division'], DEFAULT_COUNTRY)
        for team_name in (match['HomeTeam'], match['AwayTeam']):
            if pd.notna(team_name):
                register_team(cursor, team_ids, team_name, country_code)
    connection.commit()

    # save the latest Elo rating of every team
    latest = elo_ratings.sort_values('date').drop_duplicates(subset=['club', 'country'], keep='last')
    for row in latest.to_dict('records'):
        if pd.notna(row['club']) and pd.notna(row['country']) and pd.notna(row['elo']):
            team_id = team_ids[(row['club'], row['country'])]
            cursor.execute(UPDATE_ELO_SQL, (float(row['elo']), team_id))
    connection.commit()

    print(f'   Loaded {len(team_ids)} teams.')
    return team_ids
