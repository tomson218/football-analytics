"""
goals_histogram.py — Histogram: goals scored by the home or away team.
"""
import matplotlib.pyplot as plt
import pandas as pd


def draw_histogram(goals):
    """Draw a histogram with one bin for each number of goals.

    Args:
        goals: Goals scored in each match.
    """
    plt.figure(figsize=(11, 6))
    plt.hist(
        goals,
        bins=range(0, goals.max() + 2),
        color='#2E86AB',
        edgecolor='black',
        alpha=0.8
    )


def decorate(side, max_goals):
    """Add the title, axis labels, grid and ticks.

    Args:
        side: Side of the team: 'home' or 'away'.
        max_goals: Highest number of goals.
    """
    plt.title(f"Histogram of goals scored by {side} team", fontsize=16, fontweight='bold', pad=15)
    plt.xlabel("Number of goals", fontsize=12)
    plt.ylabel("Number of matches", fontsize=12)
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    plt.xticks(range(0, max_goals + 1))


def goals_histogram(matches: pd.DataFrame, goals_column: str, side: str):
    """Histogram — goals scored by the given side ('home' or 'away').

    Args:
        matches: Matches.
        goals_column: Column with the goals.
        side: Side of the team: 'home' or 'away'.
    """
    goals = matches[goals_column].dropna().astype(int)
    draw_histogram(goals)
    decorate(side, goals.max())
    plt.tight_layout()
    plt.show()
