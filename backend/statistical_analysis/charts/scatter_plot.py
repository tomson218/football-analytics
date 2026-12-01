"""
scatter_plot.py — Scatter plot + linear regression: shots on target vs goals.
"""
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LinearRegression
from common.constants import SCATTER_SIDES


def draw_regression_line(ax, X, Y):
    """Fit a linear regression and draw its line.

    Args:
        ax: Matplotlib axes to draw on.
        X: Shots on target.
        Y: Goals.
    """
    model = LinearRegression().fit(X, Y)
    label = f'y = {model.coef_[0]:.2f}x + {model.intercept_:.2f}'
    ax.plot(X, model.predict(X), color='red', label=label)


def decorate(ax, side):
    """Add the title, axis labels and legend.

    Args:
        ax: Matplotlib axes to draw on.
        side: Side of the team: 'home' or 'away'.
    """
    ax.set_title(f"Regression: Shots on target vs goals scored by {side} team")
    ax.set_xlabel(f"{side.capitalize()} shots on target")
    ax.set_ylabel(f"{side.capitalize()} goals scored")
    ax.legend()


def draw_side(ax, df, side, target_col, goals_col, color):
    """Draw one panel: the data points with their regression line.

    Args:
        ax: Matplotlib axes to draw on.
        df: Matches.
        side: Side of the team: 'home' or 'away'.
        target_col: Column with the shots on target.
        goals_col: Column with the goals.
        color: Line or point color.
    """
    X = df[target_col].values.reshape(-1, 1)
    Y = df[goals_col].values
    ax.scatter(X, Y, color=color, alpha=0.6, label='Data')
    draw_regression_line(ax, X, Y)
    decorate(ax, side)


def scatter_plot(df: pd.DataFrame):
    """Scatter plot + linear regression (shots on target vs goals).

    Args:
        df: Matches.
    """
    _, axes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, side in zip(axes, SCATTER_SIDES):
        draw_side(ax, df, *side)
    plt.tight_layout()
    plt.show()
