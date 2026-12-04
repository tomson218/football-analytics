"""
truncate_dw.py — Truncate old DW tables for restart.
"""
from common.constants import DIMENSION_TABLES, FACT_TABLES


def truncate_dw_tables(connection, cursor):
    """Truncate old DW tables (restart).

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
    """
    print('4. Truncating old DW tables...')
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
    for table in FACT_TABLES + DIMENSION_TABLES:
        cursor.execute(f"TRUNCATE TABLE {table}")
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
    connection.commit()
    print('   DW tables truncated.')
