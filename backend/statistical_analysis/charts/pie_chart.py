"""
pie_chart.py — Pie chart: share of the teams in each league.
"""
import matplotlib.pyplot as plt
import pandas as pd
from .league_data import teams_per_league


def pie_chart(matches: pd.DataFrame):
    """Pie chart with the percentage of teams in each league."""
    league_names, team_counts = teams_per_league(matches)
    plt.pie(team_counts, labels=league_names, autopct='%1.1f%%')
    plt.title("Percentage of teams in each league in seasons 2020/21–2024/25")
    plt.show()
