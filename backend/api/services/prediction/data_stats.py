"""
data_stats.py — Size of the data warehouse, read from the v_data_stats view.
"""
from mysql.connector import connect
from database.db_config import get_db_config


def get_data_stats():
    """Return total_matches, total_leagues, season_start and season_end."""
    with connect(**get_db_config()) as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT v.* FROM v_data_stats AS v")
        return cursor.fetchone()
