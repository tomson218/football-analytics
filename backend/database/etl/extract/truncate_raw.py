"""
truncate_raw.py — Truncate raw tables in football_dw for restart.
"""


def truncate_raw_tables(connection, cursor):
    """Truncate raw tables in football_dw (restart).

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
    """
    print('1. Truncating raw tables in football_dw...')
    cursor.execute("TRUNCATE TABLE raw_eloRatings")
    cursor.execute("TRUNCATE TABLE raw_Matches")
    connection.commit()
    print('   Raw tables truncated.')
