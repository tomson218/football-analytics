"""
dim_country.py — Load dim_country from raw_eloRatings + league mapping.
"""
from common.constants import DIVISION_TO_COUNTRY
from id_map import fetch_id_map

INSERT_SQL = "INSERT INTO dim_country (country_code, name) VALUES (%s, %s)"


def list_countries(df_elo):
    """Return the distinct country codes of the Elo ratings and the leagues.

    Args:
        df_elo: Elo ratings.
    """
    return list(dict.fromkeys([*df_elo['country'].dropna(), *DIVISION_TO_COUNTRY.values()]))


def load_dim_country(cnx, cursor, df_elo):
    """STEP 5: Load dim_country from raw_eloRatings + league mapping.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        df_elo: Elo ratings.
    """
    print('5. Loading dim_country...')
    countries = list_countries(df_elo)
    cursor.executemany(INSERT_SQL, [(code, code) for code in countries])
    cnx.commit()
    print(f'   Loaded {len(countries)} countries.')
    return fetch_id_map(cursor, "SELECT c.country_id, c.country_code FROM dim_country AS c")
