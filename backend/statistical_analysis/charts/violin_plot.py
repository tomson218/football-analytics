"""
violin_plot.py — Violin plot: fouls by league.
"""
import matplotlib.pyplot as plt
import pandas as pd
from .league_axes import label_league_axes
from .league_data import home_away_values_per_league


def violin_plot(matches: pd.DataFrame):
    """Violin plot of the fouls (home and away) in each league."""
    league_names, values = home_away_values_per_league(matches, 'HomeFouls', 'AwayFouls')

    plt.figure(figsize=(12, 6))
    plt.violinplot(values, showmeans=True, showmedians=True)
    label_league_axes(league_names, "Fouls", "Fouls distribution by league")
    plt.tight_layout()
    plt.show()
