"""
elo_time_series.py — Elo time series of the clubs in CLUB_COLORS.
"""
import matplotlib.pyplot as plt
from common.constants import CLUB_COLORS
from ..data_loaders import load_elo_timeseries


def select_clubs(elo_ratings):
    """Keep only the clubs from CLUB_COLORS, sorted by club and date."""
    selected = elo_ratings[elo_ratings['club'].isin(CLUB_COLORS)]
    return selected.sort_values(['club', 'MatchDate'])


def time_series_plot():
    """Line chart of the Elo rating over time, one line per club."""
    elo_ratings = select_clubs(load_elo_timeseries())

    plt.figure(figsize=(14, 8))
    for club, color in CLUB_COLORS.items():
        club_ratings = elo_ratings[elo_ratings['club'] == club]
        plt.plot(club_ratings['MatchDate'], club_ratings['elo'], label=club, color=color,
                 markersize=6, linewidth=2, linestyle='-', alpha=0.9)

    plt.title('Elo time series for top 5 teams from each league', fontsize=16, pad=20, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Elo Rating', fontsize=12)
    plt.grid(alpha=0.3, linestyle='--', linewidth=0.7)
    plt.legend(title='Club', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=11, frameon=True, fancybox=True, shadow=True)
    plt.tight_layout()
    plt.show()
