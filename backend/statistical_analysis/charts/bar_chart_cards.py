"""
bar_chart_cards.py — Bar chart: average number of cards (home vs away).
"""
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch
from common.constants import CARD_BARS, RED_CARD, YELLOW_CARD


def average_cards(df):
    """Return the average number of cards for each bar of the chart.

    Args:
        df: Matches.
    """
    return [df[column].mean().round(2) for column, _, _ in CARD_BARS]


def label_bar(bar, value):
    """Write the value above a bar.

    Args:
        bar: Matplotlib bar.
        value: Value to write.
    """
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 0.02,
        f'{value}',
        ha='center', va='bottom',
        fontsize=12, fontweight='bold', color='black'
    )


def draw_bars(values):
    """Draw one bar for each card type and side, and return the bars.

    Args:
        values: Height of each bar.
    """
    plt.figure(figsize=(10, 6))
    return plt.bar(
        [label for _, label, _ in CARD_BARS], values,
        color=[fill for _, _, (fill, _) in CARD_BARS],
        edgecolor=[edge for _, _, (_, edge) in CARD_BARS],
        linewidth=1.5,
        width=0.6
    )


def label_bars(bars, values):
    """Write the values above all bars.

    Args:
        bars: Matplotlib bars.
        values: Value of each bar.
    """
    for bar, value in zip(bars, values):
        label_bar(bar, value)


def decorate(values):
    """Add the title, axis label and grid.

    Args:
        values: Height of each bar.
    """
    plt.title('Average number of cards per match by home and away',
              fontsize=16, pad=20, fontweight='bold')
    plt.ylabel('Average number of cards', fontsize=12)
    plt.ylim(0, max(values) * 1.3)
    plt.grid(axis='y', linestyle='--', alpha=0.4)


def legend_patch(colors, label):
    """Return one legend entry.

    Args:
        colors: Fill and edge color.
        label: Label text.
    """
    fill, edge = colors
    return Patch(facecolor=fill, edgecolor=edge, label=label)


def add_legend():
    """Add the card colors legend."""
    handles = [legend_patch(YELLOW_CARD, 'Yellow card'), legend_patch(RED_CARD, 'Red card')]
    plt.legend(handles=handles, loc='upper right', fontsize=11)


def bar_chart_cards_global(df: pd.DataFrame):
    """Bar chart — average number of cards (home vs away).

    Args:
        df: Matches.
    """
    values = average_cards(df)
    label_bars(draw_bars(values), values)
    decorate(values)
    add_legend()
    plt.tight_layout()
    plt.show()
