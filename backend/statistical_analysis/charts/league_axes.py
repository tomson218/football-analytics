"""
league_axes.py — Axis labels for the charts with one box/violin per league.
"""
import matplotlib.pyplot as plt


def label_league_axes(league_names, value_name, title):
    """Title, axis labels and the league names under the boxes."""
    plt.xticks(range(1, len(league_names) + 1), league_names, rotation=45)
    plt.xlabel("League")
    plt.ylabel(value_name)
    plt.title(title)
