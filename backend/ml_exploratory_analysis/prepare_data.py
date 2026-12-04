"""
prepare_data.py — Load data from football_dw data warehouse for ML analysis.
Data comes from fact_matches table and dimensions dim_date, dim_division, dim_team.
Data in fact_matches is already cleaned by ETL (etl_raw_to_dw.py), so no cleaning needed.

Export: data/matches_cleaned.csv
"""
import mysql.connector
import pandas as pd
import os
import sys

# Add backend/ directory to path to import common/ and database/
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common.constants import MATCHES_CSV_PATH, ML_DATA_DIR
from database.db_config import get_db_config


def load_matches_from_dw() -> pd.DataFrame:
    """
    Loads data from v_matches_ml view in football_dw data warehouse.
    The view contains a subset of columns needed for the ML model (HomeNoLose):
    Division, HomeTeam, AwayTeam, HomeElo, AwayElo, Form3Home, Form5Home,
    Form3Away, Form5Away, FTResult, OddHome, OddDraw, OddAway, MaxHome,
    MaxDraw, MaxAway, Over25, Under25, MaxOver25, MaxUnder25, HandiSize,
    HandiHome, HandiAway, C_LTH, C_LTA, C_VHD, C_VAD, C_HTB, C_PHB, MatchDate
    """
    connection = mysql.connector.connect(**get_db_config())
    matches = pd.read_sql("SELECT v.* FROM v_matches_ml AS v", connection)
    connection.close()
    return matches


def print_overview(matches):
    """Print the size, columns and results distribution of the data.

    Args:
        matches: Matches with the ML columns.
    """
    print(f"Loaded {len(matches)} matches.")
    print(f"Columns: {list(matches.columns)}")
    print("\nResult distribution (FTResult):")
    print(matches["FTResult"].value_counts())


def save_matches(matches):
    """Save the matches to matches_cleaned.csv.

    Args:
        matches: Matches with the ML columns.
    """
    os.makedirs(ML_DATA_DIR, exist_ok=True)
    matches.to_csv(MATCHES_CSV_PATH, index=False)
    print(f"\nData saved to {MATCHES_CSV_PATH}")


def main():
    """Export the ML data from the warehouse to CSV."""
    print("Loading data from football_dw data warehouse...")
    matches = load_matches_from_dw()
    print_overview(matches)
    save_matches(matches)


if __name__ == "__main__":
    main()
