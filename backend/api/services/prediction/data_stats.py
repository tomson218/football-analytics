"""
prediction/data_stats.py — Query the data warehouse for dataset statistics.
Returns match count, league count, and season range.
"""
from mysql.connector import connect
from database.db_config import get_db_config


def get_data_stats():
    """
    Read the v_data_stats view and return dynamic dataset stats:
    - total_matches: number of rows in fact_matches
    - total_leagues: number of distinct divisions
    - season_start: earliest season (e.g. '2020/21')
    - season_end: latest season (e.g. '2024/25')
    """
    with connect(**get_db_config()) as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT v.* FROM v_data_stats AS v")
        return cursor.fetchone()
