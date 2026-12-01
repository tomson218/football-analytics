"""
export_raw.py — Export raw data to backend/csv/raw/.
"""
import os
from fetch_df import fetch_df

RAW_EXPORTS = [
    ('raw_eloRatings', 'raw Elo records', "SELECT re.date, re.club, re.country, re.elo FROM raw_eloRatings AS re"),
    ('raw_Matches', 'raw matches', "SELECT rm.* FROM raw_Matches AS rm"),
]


def export_table(cursor, raw_csv_dir, table, label, query):
    """Export one raw table to a CSV file.

    Args:
        cursor: MySQL cursor.
        raw_csv_dir: Folder for the exported raw files.
        table: Table name.
        label: Description of the rows shown in the message.
        query: SQL query that reads the table.
    """
    df = fetch_df(cursor, query)
    path = os.path.join(raw_csv_dir, f'{table}.csv')
    df.to_csv(path, index=False)
    print(f'   Saved {len(df)} {label} to {path}')


def export_raw_data(cursor, raw_csv_dir):
    """STEP 2c: Export raw data to backend/csv/raw/.

    Args:
        cursor: MySQL cursor.
        raw_csv_dir: Folder for the exported raw files.
    """
    print('2c. Exporting raw data to backend/csv/raw/...')
    os.makedirs(raw_csv_dir, exist_ok=True)
    for table, label, query in RAW_EXPORTS:
        export_table(cursor, raw_csv_dir, table, label, query)
