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
    return [LEAGUE_NAMES.get(division, division) for division in divisions]


def matches_in(matches, division):
    """Return the matches of one league.

    Args:
        matches: Matches.
        division: League code.
    """
    return matches[matches['Division'] == division]


def count_teams(league_matches):
    """Return the number of distinct teams.

    Args:
        league_matches: Matches of one league.
    """
    return len(set(league_matches['HomeTeam']).union(league_matches['AwayTeam']))


def combine_columns(league_matches, home_column, away_column):
    """Return the values of the home and away column as one list.

    Args:
        league_matches: Matches of one league.
        home_column: Column with the home team values.
        away_column: Column with the away team values.
    """
    return league_matches[home_column].dropna().tolist() + league_matches[away_column].dropna().tolist()


def teams_per_league(matches: pd.DataFrame) -> tuple:
    """Return league labels and the number of distinct teams in each league.

    Args:
        matches: Matches.
    """
    divisions = matches['Division'].unique()
    team_counts = [count_teams(matches_in(matches, division)) for division in divisions]
    return league_labels(divisions), team_counts


def home_away_values_per_league(matches: pd.DataFrame, home_column: str, away_column: str) -> tuple:
    """Return league labels and the combined home + away values for each league.

    Args:
        matches: Matches.
        home_column: Column with the home team values.
        away_column: Column with the away team values.
    """
    divisions = matches['Division'].unique()
    values_by_league = [combine_columns(matches_in(matches, division), home_column, away_column) for division in divisions]
    return league_labels(divisions), values_by_league
