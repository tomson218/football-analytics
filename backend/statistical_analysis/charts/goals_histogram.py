"""
goals_histogram.py — Histogram: goals scored by the home or the away team.
"""
import matplotlib.pyplot as plt
import pandas as pd


def goals_histogram(matches: pd.DataFrame, goals_column: str, side: str):
    """Histogram of the goals in goals_column, one bar for each number of goals. side is 'home' or 'away'."""
    goals = matches[goals_column].dropna().astype(int)

    plt.figure(figsize=(11, 6))
    plt.hist(goals, bins=range(0, goals.max() + 2), color='#2E86AB', edgecolor='black', alpha=0.8)
    plt.title(f"Histogram of goals scored by {side} team", fontsize=16, fontweight='bold', pad=15)
    plt.xlabel("Number of goals", fontsize=12)
    plt.ylabel("Number of matches", fontsize=12)
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    plt.xticks(range(0, goals.max() + 1))
    plt.tight_layout()
    plt.show()
