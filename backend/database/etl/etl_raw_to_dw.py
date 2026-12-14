"""
etl_raw_to_dw.py — Main ETL script for the football_dw data warehouse.

Steps:
  1. raw CSV files -> raw_eloRatings + raw_Matches
  2. clean the raw data in memory (pandas)
  3. cleaned data -> 5 dimension tables + fact_matches
  4. export: raw data to csv/raw/, dimensions to csv/clean/

Run main_dw_db.py first (it creates the tables), then this script.
"""
import os
import sys
import mysql.connector

# add backend/, database/, etl/ and the etl subfolders to the path
etl_dir = os.path.dirname(os.path.abspath(__file__))
database_dir = os.path.dirname(etl_dir)
backend_dir = os.path.dirname(database_dir)
sys.path.insert(0, backend_dir)
sys.path.insert(0, database_dir)
sys.path.insert(0, etl_dir)
for subfolder in ('extract', 'clean', 'dimensions', 'facts', 'export'):
    sys.path.insert(0, os.path.join(etl_dir, subfolder))

from db_config import get_db_config
from common.constants import CLEAN_CSV_DIR, RAW_CSV_DIR
from truncate_raw import truncate_raw_tables
from load_raw_elo import load_raw_elo
from load_raw_matches import load_raw_matches
from clean import clean
from truncate_dw import truncate_dw_tables
from load_dimensions import load_dimensions
from load_fact_matches import load_fact_matches
from fetch_dataframe import fetch_dataframe
from export_raw import export_raw_data
from export_dimensions import export_dimension_tables
from print_summary import print_summary


def main(raw_csv_dir=RAW_CSV_DIR, clean_csv_dir=CLEAN_CSV_DIR):
    """Run the whole ETL. The integration tests pass their own CSV folders."""
    print('Connecting to football_dw database...')
    connection = mysql.connector.connect(**get_db_config(), use_pure=True)
    cursor = connection.cursor()

    # extract
    truncate_raw_tables(connection, cursor)
    print('2. Loading raw data from CSV to football_dw...')
    load_raw_elo(connection, cursor, raw_csv_dir)
    load_raw_matches(connection, cursor, raw_csv_dir)
    export_raw_data(cursor, raw_csv_dir)

    # transform
    matches = fetch_dataframe(cursor, "SELECT rm.* FROM raw_Matches AS rm")
    elo_ratings = fetch_dataframe(cursor, "SELECT re.date, re.club, re.country, re.elo FROM raw_eloRatings AS re")
    matches, elo_ratings = clean(matches, elo_ratings)

    # load
    truncate_dw_tables(connection, cursor)
    dimension_maps = load_dimensions(connection, cursor, matches, elo_ratings)
    load_fact_matches(connection, cursor, matches, dimension_maps)
    export_dimension_tables(cursor, clean_csv_dir)
    print_summary(cursor)

    cursor.close()
    connection.close()

    print('\nData warehouse loaded successfully!')
    print(f'Raw data saved to: {raw_csv_dir}')
    print(f'Dimension data saved to: {clean_csv_dir}')


if __name__ == '__main__':
    main()
