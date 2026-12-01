"""
etl_raw_to_dw.py — Main ETL script for football_dw data warehouse.

Flow:
  1. Raw CSV files (eloRatings.csv, Matches.csv) → raw_eloRatings + raw_Matches (football_dw)
  2. Clean data from raw_* tables in memory (pandas)
  3. Clean data → 5 dimension tables + 1 fact table (data warehouse)
  4. CSV export: raw data to csv/raw/, dimensions to csv/clean/

Run first: main_dw_db.py (creates schema), then this script.
"""
import mysql.connector
import os
import sys

# Add backend/, database/ and etl/ subfolders to path
etl_dir = os.path.dirname(os.path.abspath(__file__))
database_dir = os.path.dirname(etl_dir)
backend_dir = os.path.dirname(database_dir)
sys.path.insert(0, backend_dir)
sys.path.insert(0, database_dir)
sys.path.insert(0, etl_dir)
for subfolder in ('extract', 'clean', 'dimensions', 'facts', 'export'):
    sys.path.insert(0, os.path.join(etl_dir, subfolder))
from db_config import get_db_config
# Import ETL modules from subfolders
from common.constants import CLEAN_CSV_DIR, RAW_CSV_DIR
from truncate_raw import truncate_raw_tables
from load_raw_elo import load_raw_elo
from load_raw_matches import load_raw_matches
from clean import clean
from truncate_dw import truncate_dw_tables
from load_dimensions import load_dimensions
from load_fact_matches import load_fact_matches
from fetch_df import fetch_df
from export_raw import export_raw_data
from export_dimensions import export_dimension_tables
from print_summary import print_summary


def connect_to_dw():
    """Connect to the database (settings from .env via db_config)."""
    print('Connecting to football_dw database...')
    return mysql.connector.connect(**get_db_config(), use_pure=True)


def extract(cnx, cursor):
    """Load the raw CSV files into the raw_* tables.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
    """
    print('2. Loading raw data from CSV to football_dw...')
    load_raw_elo(cnx, cursor)
    load_raw_matches(cnx, cursor)


def read_raw_tables(cursor):
    """Return the raw matches and Elo ratings as DataFrames.

    Args:
        cursor: MySQL cursor.
    """
    df_matches = fetch_df(cursor, "SELECT rm.* FROM raw_Matches AS rm")
    df_elo = fetch_df(cursor, "SELECT re.date, re.club, re.country, re.elo FROM raw_eloRatings AS re")
    return df_matches, df_elo


def load(cnx, cursor, df_matches, df_elo):
    """Load the dimensions, then the fact table that references them.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        df_matches: Matches.
        df_elo: Elo ratings.
    """
    dimension_maps = load_dimensions(cnx, cursor, df_matches, df_elo)
    load_fact_matches(cnx, cursor, df_matches, dimension_maps)


def run_etl(cnx, cursor):
    """Run all ETL steps in order.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
    """
    truncate_raw_tables(cnx, cursor)
    extract(cnx, cursor)
    export_raw_data(cursor, RAW_CSV_DIR)
    df_matches, df_elo = clean(*read_raw_tables(cursor))
    truncate_dw_tables(cnx, cursor)
    load(cnx, cursor, df_matches, df_elo)
    export_dimension_tables(cursor, CLEAN_CSV_DIR)
    print_summary(cursor)


def print_completion():
    """Print that the ETL has finished and where the CSV files are."""
    print('\nData warehouse loaded successfully!')
    print(f'Raw data saved to: {RAW_CSV_DIR}')
    print(f'Dimension data saved to: {CLEAN_CSV_DIR}')


def main():
    """Connect to the database and run the ETL."""
    cnx = connect_to_dw()
    cursor = cnx.cursor()
    run_etl(cnx, cursor)
    cursor.close()
    cnx.close()
    print_completion()


if __name__ == '__main__':
    main()
