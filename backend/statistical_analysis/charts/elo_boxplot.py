"""
elo_boxplot.py — Box plot: Elo distribution by league.
"""
import matplotlib.pyplot as plt
import pandas as pd
from .league_axes import label_league_axes
from .league_data import home_away_values_per_league


def draw_boxes(values_by_league):
    """Draw one box for each league.

    Args:
        values_by_league: Values of each league.
    """
    plt.figure(figsize=(12, 6))
    plt.boxplot(values_by_league, patch_artist=True,
                boxprops=dict(facecolor='lightblue'), medianprops=dict(color='blue'))


def box_plot(matches: pd.DataFrame):
    """Box plot — Elo rating distribution by league.

    Args:
        matches: Matches.
    """
    league_names, values_by_league = home_away_values_per_league(matches, 'HomeElo', 'AwayElo')
    draw_boxes(values_by_league)
    label_league_axes(league_names, "Elo Rating", "Elo rating distribution by league")
    plt.tight_layout()
    plt.show()
