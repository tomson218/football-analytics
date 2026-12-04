"""
league_axes.py — Axis labels shared by the per-league distribution charts.
"""
import matplotlib.pyplot as plt


def label_league_axes(league_names, value_name, title):
    """Add the title, axis labels and league names.

    Args:
        league_names: League names, in drawing order.
        value_name: Label of the y axis.
        title: Title text.
    """
    plt.xticks(range(1, len(league_names) + 1), league_names, rotation=45)
    plt.xlabel("League")
    plt.ylabel(value_name)
    plt.title(title)
