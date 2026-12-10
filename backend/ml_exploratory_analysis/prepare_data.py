"""
prepare_data.py — Export the ML data from the football_dw warehouse to CSV.

The data comes from the v_matches_ml view. It is already cleaned by the ETL,
so nothing is cleaned here.

Export: data/matches_cleaned.csv
"""
import os
import sys
import mysql.connector
import pandas as pd

# so that common/ and database/ can be imported
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common.constants import MATCHES_CSV_PATH, ML_DATA_DIR
from database.db_config import get_db_config


def main():
    print("Loading data from football_dw data warehouse...")
    connection = mysql.connector.connect(**get_db_config())
    matches = pd.read_sql("SELECT v.* FROM v_matches_ml AS v", connection)
    connection.close()

    print(f"Loaded {len(matches)} matches.")
    print(f"Columns: {list(matches.columns)}")
    print("\nResult distribution (FTResult):")
    print(matches["FTResult"].value_counts())

    os.makedirs(ML_DATA_DIR, exist_ok=True)
    matches.to_csv(MATCHES_CSV_PATH, index=False)
    print(f"\nData saved to {MATCHES_CSV_PATH}")


if __name__ == "__main__":
    main()
