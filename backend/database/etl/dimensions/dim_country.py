"""
dim_country.py — Load dim_country from raw_eloRatings + league mapping.
"""
from common.constants import DIVISION_TO_COUNTRY
from id_map import fetch_id_map

INSERT_SQL = "INSERT INTO dim_country (country_code, name) VALUES (%s, %s)"


def list_countries(elo_ratings):
    """Return the distinct country codes of the Elo ratings and the leagues.

    Args:
        elo_ratings: Elo ratings.
    """
    return list(dict.fromkeys([*elo_ratings['country'].dropna(), *DIVISION_TO_COUNTRY.values()]))


def load_dim_country(connection, cursor, elo_ratings):
    """STEP 5: Load dim_country from raw_eloRatings + league mapping.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        elo_ratings: Elo ratings.
    """
    print('5. Loading dim_country...')
    countries = list_countries(elo_ratings)
    cursor.executemany(INSERT_SQL, [(country_code, country_code) for country_code in countries])
    connection.commit()
    print(f'   Loaded {len(countries)} countries.')
    return fetch_id_map(cursor, "SELECT c.country_id, c.country_code FROM dim_country AS c")
