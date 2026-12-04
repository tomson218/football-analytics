"""
export_dimensions.py — Export 5 dimension tables to backend/csv/clean/.
"""
import os
from common.constants import DIMENSION_TABLES
from fetch_dataframe import fetch_dataframe


def export_table(cursor, clean_csv_dir, table):
    """Export one dimension table to a CSV file.

    Args:
        cursor: MySQL cursor.
        clean_csv_dir: Folder for the exported dimension files.
        table: Table name.
    """
    table_data = fetch_dataframe(cursor, f"SELECT t.* FROM {table} AS t")
    table_data.to_csv(os.path.join(clean_csv_dir, f'{table}.csv'), index=False)
    print(f'   {table}: {len(table_data)} records')


def export_dimension_tables(cursor, clean_csv_dir):
    """STEP 11: Export 5 dimension tables to backend/csv/clean/.

    Args:
        cursor: MySQL cursor.
        clean_csv_dir: Folder for the exported dimension files.
    """
    print('11. Exporting dimension tables to backend/csv/clean/...')
    os.makedirs(clean_csv_dir, exist_ok=True)
    for table in DIMENSION_TABLES:
        export_table(cursor, clean_csv_dir, table)
