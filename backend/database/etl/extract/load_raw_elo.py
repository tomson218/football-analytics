"""
load_raw_elo.py — Load eloRatings.csv → raw_eloRatings (DW).
"""
import os
import pandas as pd
from batching import insert_in_batches
from common.constants import BATCH_SIZE, END_DATE, RAW_CSV_DIR, START_DATE

INSERT_SQL = "INSERT INTO raw_eloRatings (date, club, country, elo) VALUES (%s, %s, %s, %s)"


def read_elo():
    """Read the Elo ratings from the configured date range."""
    df = pd.read_csv(os.path.join(RAW_CSV_DIR, 'raw_eloRatings.csv'))
    return df[df['date'].between(START_DATE, END_DATE)]


def load_raw_elo(cnx, cursor):
    """Load eloRatings.csv → raw_eloRatings (DW).

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
    """
    print('   2a. Loading eloRatings.csv -> raw_eloRatings (DW)...')
    rows = read_elo().values.tolist()
    insert_in_batches(cnx, cursor, INSERT_SQL, rows, BATCH_SIZE)
    print(f'   Loaded {len(rows)} Elo records to raw_eloRatings (DW).')
