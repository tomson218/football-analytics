"""
print_summary.py — Print data warehouse summary.
"""
from common.constants import DIMENSION_TABLES, FACT_TABLES, RAW_TABLES


def print_summary(cursor):
    """STEP 12: Data warehouse summary.

    Args:
        cursor: MySQL cursor.
    """
    print('\n=== DATA WAREHOUSE SUMMARY ===')
    for table in DIMENSION_TABLES + FACT_TABLES + RAW_TABLES:
        cursor.execute(f"SELECT COUNT(*) AS records FROM {table} AS t")
        print(f"  {table + ':':<16}{cursor.fetchone()[0]} records")
