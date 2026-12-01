"""
league_data.py — Per-league data shared by the league charts.
"""
import pandas as pd
from common.constants import LEAGUE_NAMES


def league_labels(divisions) -> list:
    """Display names for division codes.

    Args:
        divisions: League codes.
    """
    return [LEAGUE_NAMES.get(div, div) for div in divisions]


def matches_in(df, division):
    """Return the matches of one league.

    Args:
        df: Matches.
        division: League code.
    """
    return df[df['Division'] == division]


def count_teams(df_div):
    """Return the number of distinct teams.

    Args:
        df_div: Matches of one league.
    """
    return len(set(df_div['HomeTeam']).union(df_div['AwayTeam']))


def combine_columns(df_div, home_col, away_col):
    """Return the values of the home and away column as one list.

    Args:
        df_div: Matches of one league.
        home_col: Column with the home team values.
        away_col: Column with the away team values.
    """
    return df_div[home_col].dropna().tolist() + df_div[away_col].dropna().tolist()


def teams_per_league(df: pd.DataFrame) -> tuple:
    """Return league labels and the number of distinct teams in each league.

    Args:
        df: Matches.
    """
    divisions = df['Division'].unique()
    counts = [count_teams(matches_in(df, div)) for div in divisions]
    return league_labels(divisions), counts


def home_away_values_per_league(df: pd.DataFrame, home_col: str, away_col: str) -> tuple:
    """Return league labels and the combined home + away values for each league.

    Args:
        df: Matches.
        home_col: Column with the home team values.
        away_col: Column with the away team values.
    """
    divisions = df['Division'].unique()
    values = [combine_columns(matches_in(df, div), home_col, away_col) for div in divisions]
    return league_labels(divisions), values
