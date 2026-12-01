"""
league_axes.py — Axis labels shared by the per-league distribution charts.
"""
import matplotlib.pyplot as plt


def label_league_axes(labels, ylabel, title):
    """Add the title, axis labels and league names.

    Args:
        labels: League names, in drawing order.
        ylabel: Label of the y axis.
        title: Title text.
    """
    plt.xticks(range(1, len(labels) + 1), labels, rotation=45)
    plt.xlabel("League")
    plt.ylabel(ylabel)
    plt.title(title)
