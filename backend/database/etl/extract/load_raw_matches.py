"""
load_raw_matches.py — Load Matches.csv → raw_Matches (DW) with filter.
"""
import os
import pandas as pd
from batching import insert_in_batches
from common.constants import BATCH_SIZE, END_DATE, RAW_CSV_DIR, RAW_MATCHES_COLUMNS, START_DATE, TOP_LEAGUES

INSERT_SQL = (
    f"INSERT INTO raw_Matches ({', '.join(RAW_MATCHES_COLUMNS)}) "
    f"VALUES ({', '.join(['%s'] * len(RAW_MATCHES_COLUMNS))})"
)


def is_top_league(df):
    """Return a mask of the matches played in the configured leagues.

    Args:
        df: Matches.
    """
    return df['Division'].isin(TOP_LEAGUES)


def is_in_date_range(df):
    """Return a mask of the matches played in the configured date range.

    Args:
        df: Matches.
    """
    return df['MatchDate'].between(START_DATE, END_DATE)


def read_matches():
    """Read the matches of the top leagues from the configured date range."""
    df = pd.read_csv(os.path.join(RAW_CSV_DIR, 'raw_Matches.csv'))
    return df[is_top_league(df) & is_in_date_range(df)]


def to_sql_rows(df):
    """Rows as lists, with NaN replaced by None for mysql.connector.

    Args:
        df: DataFrame to convert.
    """
    return df.astype(object).where(df.notna(), None).values.tolist()


def load_raw_matches(cnx, cursor):
    """Load Matches.csv → raw_Matches (DW) with filter: top leagues + dates.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
    """
    print('   2b. Loading Matches.csv -> raw_Matches (DW)...')
    rows = to_sql_rows(read_matches())
    insert_in_batches(cnx, cursor, INSERT_SQL, rows, BATCH_SIZE)
    print(f'   Loaded {len(rows)} matches to raw_Matches (DW).')
