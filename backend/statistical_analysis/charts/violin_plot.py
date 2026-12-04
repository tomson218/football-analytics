"""
violin_plot.py — Violin plot: fouls by league.
"""
import matplotlib.pyplot as plt
import pandas as pd
from .league_axes import label_league_axes
from .league_data import home_away_values_per_league


def draw_violins(values_by_league):
    """Draw one violin for each league.

    Args:
        values_by_league: Values of each league.
    """
    plt.figure(figsize=(12, 6))
    plt.violinplot(values_by_league, showmeans=True, showmedians=True)


def violin_plot(matches: pd.DataFrame):
    """Violin plot — fouls by league.

    Args:
        matches: Matches.
    """
    league_names, values_by_league = home_away_values_per_league(matches, 'HomeFouls', 'AwayFouls')
    draw_violins(values_by_league)
    label_league_axes(league_names, "Fouls", "Fouls distribution by league")
    plt.tight_layout()
    plt.show()
