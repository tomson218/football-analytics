"""
dim_division.py — Load dim_division.
"""
from common.constants import DEFAULT_COUNTRY, DIVISION_TO_COUNTRY
from id_map import fetch_id_map

INSERT_SQL = "INSERT INTO dim_division (division_code, name, country_code, country_name) VALUES (%s, %s, %s, %s)"


def build_division_record(division):
    """Return the dim_division record of one league.

    Args:
        division: League code.
    """
    country_code = DIVISION_TO_COUNTRY.get(division, DEFAULT_COUNTRY)
    return division, f'Division {division}', country_code, country_code


def load_dim_division(connection, cursor, matches):
    """STEP 6: Load dim_division.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        matches: Matches.
    """
    print('6. Loading dim_division...')
    divisions = matches['Division'].dropna().unique()
    cursor.executemany(INSERT_SQL, [build_division_record(division) for division in divisions])
    connection.commit()
    print(f'   Loaded {len(divisions)} divisions.')
    return fetch_id_map(cursor, "SELECT dv.division_id, dv.division_code FROM dim_division AS dv")
