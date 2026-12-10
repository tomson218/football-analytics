"""
bar_chart_cards.py — Bar chart: average number of cards per match (home vs away).
"""
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch
from common.constants import CARD_BARS, RED_CARD, YELLOW_CARD


def average_cards(matches):
    """Average number of cards for every bar of the chart (same order as CARD_BARS)."""
    return [matches[bar.column].mean().round(2) for bar in CARD_BARS]


def bar_chart_cards_global(matches: pd.DataFrame):
    """Bar chart with the average yellow and red cards of home and away teams."""
    averages = average_cards(matches)

    plt.figure(figsize=(10, 6))
    bars = plt.bar(
        [bar.label for bar in CARD_BARS], averages,
        color=[bar.colors.fill for bar in CARD_BARS],
        edgecolor=[bar.colors.edge for bar in CARD_BARS],
        linewidth=1.5,
        width=0.6,
    )
    for bar, average in zip(bars, averages):
        plt.text(bar.get_x() + bar.get_width() / 2, average + 0.02, f'{average}',
                 ha='center', va='bottom', fontsize=12, fontweight='bold', color='black')

    plt.title('Average number of cards per match by home and away', fontsize=16, pad=20, fontweight='bold')
    plt.ylabel('Average number of cards', fontsize=12)
    plt.ylim(0, max(averages) * 1.3)
    plt.grid(axis='y', linestyle='--', alpha=0.4)

    legend = [
        Patch(facecolor=YELLOW_CARD.fill, edgecolor=YELLOW_CARD.edge, label='Yellow card'),
        Patch(facecolor=RED_CARD.fill, edgecolor=RED_CARD.edge, label='Red card'),
    ]
    plt.legend(handles=legend, loc='upper right', fontsize=11)
    plt.tight_layout()
    plt.show()
