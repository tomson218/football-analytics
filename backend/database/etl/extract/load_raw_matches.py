"""
load_raw_matches.py — Load raw_Matches.csv -> raw_Matches (DW), only the top leagues and the date range.
"""
import os
import pandas as pd
from batching import insert_in_batches
from common.constants import BATCH_SIZE, END_DATE, RAW_MATCHES_COLUMNS, START_DATE, TOP_LEAGUES

INSERT_SQL = (
    f"INSERT INTO raw_Matches ({', '.join(RAW_MATCHES_COLUMNS)}) "
    f"VALUES ({', '.join(['%s'] * len(RAW_MATCHES_COLUMNS))})"
)


def filter_matches(matches):
    """Keep only the matches of TOP_LEAGUES played between START_DATE and END_DATE."""
    in_top_league = matches['Division'].isin(TOP_LEAGUES)
    in_date_range = matches['MatchDate'].between(START_DATE, END_DATE)
    return matches[in_top_league & in_date_range]


def to_sql_rows(df):
    """Rows as lists, NaN replaced by None (mysql.connector doesn't accept NaN)."""
    return df.astype(object).where(df.notna(), None).values.tolist()


def load_raw_matches(connection, cursor, raw_csv_dir):
    """Load raw_Matches.csv from raw_csv_dir into raw_Matches."""
    print('   2b. Loading Matches.csv -> raw_Matches (DW)...')
    matches = pd.read_csv(os.path.join(raw_csv_dir, 'raw_Matches.csv'))
    rows = to_sql_rows(filter_matches(matches))
    insert_in_batches(connection, cursor, INSERT_SQL, rows, BATCH_SIZE)
    print(f'   Loaded {len(rows)} matches to raw_Matches (DW).')
