"""
league_data.py — Data per league, used by the league charts.
"""
import pandas as pd
from common.constants import LEAGUE_NAMES


def league_labels(divisions):
    """League names for the division codes (the code itself if the league is unknown)."""
    return [LEAGUE_NAMES.get(division, division) for division in divisions]


def teams_per_league(matches: pd.DataFrame):
    """Return the league names and how many different teams played in each league."""
    divisions = matches['Division'].unique()
    team_counts = []
    for division in divisions:
        league = matches[matches['Division'] == division]
        teams = set(league['HomeTeam']) | set(league['AwayTeam'])
        team_counts.append(len(teams))
    return league_labels(divisions), team_counts


def home_away_values_per_league(matches: pd.DataFrame, home_column: str, away_column: str):
    """Return the league names and, for each league, the home values followed by the away values."""
    divisions = matches['Division'].unique()
    values = []
    for division in divisions:
        league = matches[matches['Division'] == division]
        values.append(league[home_column].dropna().tolist() + league[away_column].dropna().tolist())
    return league_labels(divisions), values
