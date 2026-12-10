"""
elo_boxplot.py — Box plot: Elo ratings by league.
"""
import matplotlib.pyplot as plt
import pandas as pd
from .league_axes import label_league_axes
from .league_data import home_away_values_per_league


def box_plot(matches: pd.DataFrame):
    """Box plot of the Elo ratings (home and away) in each league."""
    league_names, values = home_away_values_per_league(matches, 'HomeElo', 'AwayElo')

    plt.figure(figsize=(12, 6))
    plt.boxplot(values, patch_artist=True, boxprops=dict(facecolor='lightblue'), medianprops=dict(color='blue'))
    label_league_axes(league_names, "Elo Rating", "Elo rating distribution by league")
    plt.tight_layout()
    plt.show()
