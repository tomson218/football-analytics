"""
elo_boxplot.py — Box plot: Elo distribution by league.
"""
import matplotlib.pyplot as plt
import pandas as pd
from .league_axes import label_league_axes
from .league_data import home_away_values_per_league


def draw_boxes(values):
    """Draw one box for each league.

    Args:
        values: Values of each league.
    """
    plt.figure(figsize=(12, 6))
    plt.boxplot(values, patch_artist=True,
                boxprops=dict(facecolor='lightblue'), medianprops=dict(color='blue'))


def box_plot(df: pd.DataFrame):
    """Box plot — Elo rating distribution by league.

    Args:
        df: Matches.
    """
    labels, values = home_away_values_per_league(df, 'HomeElo', 'AwayElo')
    draw_boxes(values)
    label_league_axes(labels, "Elo Rating", "Elo rating distribution by league")
    plt.tight_layout()
    plt.show()
