"""
scatter_plot.py — Scatter plot + linear regression: shots on target vs goals.
"""
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LinearRegression
from common.constants import SCATTER_SIDES


def scatter_plot(matches: pd.DataFrame):
    """Two scatter plots (home and away) of shots on target vs goals, each with a regression line."""
    panels = plt.figure(figsize=(12, 5)).subplots(1, 2)

    for panel, (side, shots_column, goals_column, color) in zip(panels, SCATTER_SIDES):
        X = matches[shots_column].values.reshape(-1, 1)
        y = matches[goals_column].values
        panel.scatter(X, y, color=color, alpha=0.6, label='Data')

        regression = LinearRegression().fit(X, y)
        line_label = f'y = {regression.coef_[0]:.2f}x + {regression.intercept_:.2f}'
        panel.plot(X, regression.predict(X), color='red', label=line_label)

        panel.set_title(f"Regression: Shots on target vs goals scored by {side} team")
        panel.set_xlabel(f"{side.capitalize()} shots on target")
        panel.set_ylabel(f"{side.capitalize()} goals scored")
        panel.legend()

    plt.tight_layout()
    plt.show()
