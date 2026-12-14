"""
load_raw_elo.py — Load raw_eloRatings.csv -> raw_eloRatings (DW), only the configured date range.
"""
import os
import pandas as pd
from batching import insert_in_batches
from common.constants import BATCH_SIZE, END_DATE, START_DATE

INSERT_SQL = "INSERT INTO raw_eloRatings (date, club, country, elo) VALUES (%s, %s, %s, %s)"


def load_raw_elo(connection, cursor, raw_csv_dir):
    """Load raw_eloRatings.csv from raw_csv_dir into raw_eloRatings."""
    print('   2a. Loading eloRatings.csv -> raw_eloRatings (DW)...')
    elo = pd.read_csv(os.path.join(raw_csv_dir, 'raw_eloRatings.csv'))
    elo = elo[elo['date'].between(START_DATE, END_DATE)]
    rows = elo.values.tolist()
    insert_in_batches(connection, cursor, INSERT_SQL, rows, BATCH_SIZE)
    print(f'   Loaded {len(rows)} Elo records to raw_eloRatings (DW).')
