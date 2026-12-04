"""
matches_loader.py — Loads match data from v_matches_enriched view in football_dw.
Used by the statistics and chart entry points.
"""
import pandas as pd
from common.columns import convert_to_int, convert_to_numeric
from common.constants import FORM_COLUMNS, GOAL_COLUMNS, MATCH_STATS_COLUMNS, NUMERIC_COLUMNS
from .read_sql import read_sql_to_dataframe


def load_enriched_matches() -> pd.DataFrame:
    """
    Loads data from v_matches_enriched view in football_dw data warehouse.
    The view contains all match columns with joined dimensions (dim_date,
    dim_division, dim_team x2).
    Returns DataFrame with columns: Division, HomeTeam, AwayTeam, HomeElo, AwayElo,
    Form3Home, Form5Home, Form3Away, Form5Away, FTHome, FTAway, FTResult,
    HTHome, HTAway, HTResult, HomeShots, AwayShots, HomeTarget, AwayTarget,
    HomeFouls, AwayFouls, HomeCorners, AwayCorners, HomeYellow, AwayYellow,
    HomeRed, AwayRed, OddHome, OddDraw, OddAway, MaxHome, MaxDraw, MaxAway,
    Over25, Under25, MaxOver25, MaxUnder25, HandiSize, HandiHome, HandiAway,
    C_LTH, C_LTA, C_VHD, C_VAD, C_HTB, C_PHB, MatchDate
    """
    matches = read_sql_to_dataframe("SELECT v.* FROM v_matches_enriched AS v")
    convert_to_numeric(matches, NUMERIC_COLUMNS)
    convert_to_int(matches, FORM_COLUMNS + GOAL_COLUMNS + MATCH_STATS_COLUMNS)
    return matches


def load_matches_with_log():
    """Load the matches and print how many were loaded."""
    print("Loading data from MySQL database...")
    matches = load_enriched_matches()
    print(f"Loaded {len(matches)} matches.\n")
    return matches
