"""
elo_time_series.py — Elo time series for top 5 teams.
"""
import matplotlib.pyplot as plt
from common.constants import CLUB_COLORS
from ..data_loaders import load_elo_timeseries_df


def select_clubs(elo_df):
    """Return the Elo ratings of the charted clubs, sorted by club and date.

    Args:
        elo_df: Elo ratings over time.
    """
    selected = elo_df[elo_df['club'].isin(CLUB_COLORS)]
    return selected.sort_values(['club', 'MatchDate'])


def draw_club(data, club, color):
    """Draw the Elo line of one club.

    Args:
        data: Elo ratings of the club.
        club: Club name.
        color: Line or point color.
    """
    plt.plot(
        data['MatchDate'], data['elo'],
        label=club,
        color=color,
        markersize=6,
        linewidth=2,
        linestyle='-',
        alpha=0.9
    )


def draw_clubs(elo_df):
    """Draw the Elo lines of all charted clubs.

    Args:
        elo_df: Elo ratings over time.
    """
    plt.figure(figsize=(14, 8))
    for club, color in CLUB_COLORS.items():
        draw_club(elo_df[elo_df['club'] == club], club, color)


def decorate():
    """Add the title, axis labels and grid."""
    plt.title('Elo time series for top 5 teams from each league',
              fontsize=16, pad=20, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Elo Rating', fontsize=12)
    plt.grid(alpha=0.3, linestyle='--', linewidth=0.7)


def add_legend():
    """Add the clubs legend next to the chart."""
    plt.legend(
        title='Club',
        bbox_to_anchor=(1.05, 1),
        loc='upper left',
        fontsize=11,
        frameon=True,
        fancybox=True,
        shadow=True
    )


def time_series_plot():
    """Elo time series for top 5 teams."""
    draw_clubs(select_clubs(load_elo_timeseries_df()))
    decorate()
    add_legend()
    plt.tight_layout()
    plt.show()
