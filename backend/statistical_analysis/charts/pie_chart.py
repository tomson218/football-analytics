"""
pie_chart.py — Pie chart: percentage of teams in leagues.
"""
import matplotlib.pyplot as plt
import pandas as pd
from .league_data import teams_per_league


def pie_chart(matches: pd.DataFrame):
    """Pie chart — percentage of teams in each league.

    Args:
        matches: Matches.
    """
    league_names, team_counts = teams_per_league(matches)

    plt.pie(team_counts, labels=league_names, autopct='%1.1f%%')
    plt.title("Percentage of teams in each league in seasons 2020/21–2024/25")
    plt.show()
