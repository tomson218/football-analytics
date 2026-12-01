"""
bar_chart.py — Bar chart: number of teams in each league.
"""
import matplotlib.pyplot as plt
import pandas as pd
from common.constants import LEAGUE_COLORS
from .league_data import teams_per_league


def label_bar(bar):
    """Write the value above a bar.

    Args:
        bar: Matplotlib bar.
    """
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width() / 2., height + 0.3,
             f'{int(height)}', ha='center', va='bottom', fontsize=12, fontweight='bold')


def draw_bars(labels, counts):
    """Draw one labelled bar for each league.

    Args:
        labels: League names.
        counts: Number of teams in each league.
    """
    plt.figure(figsize=(10, 6))
    for bar in plt.bar(labels, counts, color=LEAGUE_COLORS):
        label_bar(bar)


def decorate(counts):
    """Add the title, axis labels and grid.

    Args:
        counts: Number of teams in each league.
    """
    plt.title("Number of teams in each league in seasons 2020/21–2024/25", fontsize=16, pad=20)
    plt.ylabel("Number of teams", fontsize=12)
    plt.xlabel("League", fontsize=12)
    plt.ylim(0, max(counts) * 1.15)
    plt.grid(axis='y', linestyle='--', alpha=0.3)


def bar_chart(df: pd.DataFrame):
    """Bar chart — number of teams in each league.

    Args:
        df: Matches.
    """
    labels, counts = teams_per_league(df)
    draw_bars(labels, counts)
    decorate(counts)
    plt.show()
