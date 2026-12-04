"""
scatter_plot.py — Scatter plot + linear regression: shots on target vs goals.
"""
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LinearRegression
from common.constants import SCATTER_SIDES


def draw_regression_line(panel, shots_on_target, goals):
    """Fit a linear regression and draw its line.

    Args:
        panel: Matplotlib axes to draw on.
        shots_on_target: Shots on target.
        goals: Goals.
    """
    regression = LinearRegression().fit(shots_on_target, goals)
    line_label = f'y = {regression.coef_[0]:.2f}x + {regression.intercept_:.2f}'
    panel.plot(shots_on_target, regression.predict(shots_on_target), color='red', label=line_label)


def decorate(panel, side):
    """Add the title, axis labels and legend.

    Args:
        panel: Matplotlib axes to draw on.
        side: Side of the team: 'home' or 'away'.
    """
    panel.set_title(f"Regression: Shots on target vs goals scored by {side} team")
    panel.set_xlabel(f"{side.capitalize()} shots on target")
    panel.set_ylabel(f"{side.capitalize()} goals scored")
    panel.legend()


def draw_side(panel, matches, side, shots_column, goals_column, color):
    """Draw one panel: the data points with their regression line.

    Args:
        panel: Matplotlib axes to draw on.
        matches: Matches.
        side: Side of the team: 'home' or 'away'.
        shots_column: Column with the shots on target.
        goals_column: Column with the goals.
        color: Line or point color.
    """
    shots_on_target = matches[shots_column].values.reshape(-1, 1)
    goals = matches[goals_column].values
    panel.scatter(shots_on_target, goals, color=color, alpha=0.6, label='Data')
    draw_regression_line(panel, shots_on_target, goals)
    decorate(panel, side)


def scatter_plot(matches: pd.DataFrame):
    """Scatter plot + linear regression (shots on target vs goals).

    Args:
        matches: Matches.
    """
    panels = plt.figure(figsize=(12, 5)).subplots(1, 2)
    for panel, side in zip(panels, SCATTER_SIDES):
        draw_side(panel, matches, *side)
    plt.tight_layout()
    plt.show()
