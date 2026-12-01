"""
violin_plot.py — Violin plot: fouls by league.
"""
import matplotlib.pyplot as plt
import pandas as pd
from .league_axes import label_league_axes
from .league_data import home_away_values_per_league


def draw_violins(values):
    """Draw one violin for each league.

    Args:
        values: Values of each league.
    """
    plt.figure(figsize=(12, 6))
    plt.violinplot(values, showmeans=True, showmedians=True)


def violin_plot(df: pd.DataFrame):
    """Violin plot — fouls by league.

    Args:
        df: Matches.
    """
    labels, values = home_away_values_per_league(df, 'HomeFouls', 'AwayFouls')
    draw_violins(values)
    label_league_axes(labels, "Fouls", "Fouls distribution by league")
    plt.tight_layout()
    plt.show()
