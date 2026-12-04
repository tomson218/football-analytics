"""
bar_chart_cards.py — Bar chart: average number of cards (home vs away).
"""
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch
from common.constants import CARD_BARS, RED_CARD, YELLOW_CARD


def average_cards(matches):
    """Return the average number of cards for each bar of the chart.

    Args:
        matches: Matches.
    """
    return [matches[bar.column].mean().round(2) for bar in CARD_BARS]


def label_bar(bar, card_average):
    """Write the value above a bar.

    Args:
        bar: Matplotlib bar.
        card_average: Value to write.
    """
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        card_average + 0.02,
        f'{card_average}',
        ha='center', va='bottom',
        fontsize=12, fontweight='bold', color='black'
    )


def draw_bars(card_averages):
    """Draw one bar for each card type and side, and return the bars.

    Args:
        card_averages: Height of each bar.
    """
    plt.figure(figsize=(10, 6))
    return plt.bar(
        [bar.label for bar in CARD_BARS], card_averages,
        color=[bar.colors.fill for bar in CARD_BARS],
        edgecolor=[bar.colors.edge for bar in CARD_BARS],
        linewidth=1.5,
        width=0.6
    )


def label_bars(bars, card_averages):
    """Write the values above all bars.

    Args:
        bars: Matplotlib bars.
        card_averages: Value of each bar.
    """
    for bar, card_average in zip(bars, card_averages):
        label_bar(bar, card_average)


def decorate(card_averages):
    """Add the title, axis label and grid.

    Args:
        card_averages: Height of each bar.
    """
    plt.title('Average number of cards per match by home and away',
              fontsize=16, pad=20, fontweight='bold')
    plt.ylabel('Average number of cards', fontsize=12)
    plt.ylim(0, max(card_averages) * 1.3)
    plt.grid(axis='y', linestyle='--', alpha=0.4)


def legend_patch(colors, label):
    """Return one legend entry.

    Args:
        colors: Fill and edge color.
        label: Label text.
    """
    return Patch(facecolor=colors.fill, edgecolor=colors.edge, label=label)


def add_legend():
    """Add the card colors legend."""
    handles = [legend_patch(YELLOW_CARD, 'Yellow card'), legend_patch(RED_CARD, 'Red card')]
    plt.legend(handles=handles, loc='upper right', fontsize=11)


def bar_chart_cards_global(matches: pd.DataFrame):
    """Bar chart — average number of cards (home vs away).

    Args:
        matches: Matches.
    """
    card_averages = average_cards(matches)
    label_bars(draw_bars(card_averages), card_averages)
    decorate(card_averages)
    add_legend()
    plt.tight_layout()
    plt.show()
