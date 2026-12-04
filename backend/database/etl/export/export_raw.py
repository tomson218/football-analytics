"""
export_raw.py — Export raw data to backend/csv/raw/.
"""
import os
from fetch_dataframe import fetch_dataframe

RAW_EXPORTS = [
    ('raw_eloRatings', 'raw Elo records', "SELECT re.date, re.club, re.country, re.elo FROM raw_eloRatings AS re"),
    ('raw_Matches', 'raw matches', "SELECT rm.* FROM raw_Matches AS rm"),
]


def export_table(cursor, raw_csv_dir, table, row_description, query):
    """Export one raw table to a CSV file.

    Args:
        cursor: MySQL cursor.
        raw_csv_dir: Folder for the exported raw files.
        table: Table name.
        row_description: Description of the rows shown in the message.
        query: SQL query that reads the table.
    """
    table_data = fetch_dataframe(cursor, query)
    csv_path = os.path.join(raw_csv_dir, f'{table}.csv')
    table_data.to_csv(csv_path, index=False)
    print(f'   Saved {len(table_data)} {row_description} to {csv_path}')


def export_raw_data(cursor, raw_csv_dir):
    """STEP 2c: Export raw data to backend/csv/raw/.

    Args:
        cursor: MySQL cursor.
        raw_csv_dir: Folder for the exported raw files.
    """
    print('2c. Exporting raw data to backend/csv/raw/...')
    os.makedirs(raw_csv_dir, exist_ok=True)
    for table, row_description, query in RAW_EXPORTS:
        export_table(cursor, raw_csv_dir, table, row_description, query)
