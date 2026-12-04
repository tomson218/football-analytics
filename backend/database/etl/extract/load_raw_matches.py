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


def is_top_league(matches):
    """Return a mask of the matches played in the configured leagues.

    Args:
        matches: Matches.
    """
    return matches['Division'].isin(TOP_LEAGUES)


def is_in_date_range(matches):
    """Return a mask of the matches played in the configured date range.

    Args:
        matches: Matches.
    """
    return matches['MatchDate'].between(START_DATE, END_DATE)


def read_matches():
    """Read the matches of the top leagues from the configured date range."""
    matches = pd.read_csv(os.path.join(RAW_CSV_DIR, 'raw_Matches.csv'))
    return matches[is_top_league(matches) & is_in_date_range(matches)]


def to_sql_rows(dataframe):
    """Rows as lists, with NaN replaced by None for mysql.connector.

    Args:
        dataframe: DataFrame to convert.
    """
    return dataframe.astype(object).where(dataframe.notna(), None).values.tolist()


def load_raw_matches(connection, cursor):
    """Load Matches.csv → raw_Matches (DW) with filter: top leagues + dates.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
    """
    print('   2b. Loading Matches.csv -> raw_Matches (DW)...')
    rows = to_sql_rows(read_matches())
    insert_in_batches(connection, cursor, INSERT_SQL, rows, BATCH_SIZE)
    print(f'   Loaded {len(rows)} matches to raw_Matches (DW).')
