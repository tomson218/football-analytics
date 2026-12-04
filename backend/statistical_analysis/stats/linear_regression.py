"""
linear_regression.py — Linear regression: shots on target vs goals.
Combines home and away data.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


def stack_columns(matches, home_column, away_column):
    """Return the values of the home column followed by those of the away column.

    Args:
        matches: Matches.
        home_column: Column with the home team values.
        away_column: Column with the away team values.
    """
    return np.concatenate([matches[home_column].values, matches[away_column].values])


def linear_regression(matches: pd.DataFrame):
    """
    Simple linear regression: shots on target (X) vs goals (Y).
    Combines home and away data.
    Returns coefficients (a, b) where Y = a*X + b.

    Args:
        matches: Matches.
    """
    shots_on_target = stack_columns(matches, "HomeTarget", "AwayTarget").reshape(-1, 1)
    goals = stack_columns(matches, "FTHome", "FTAway")
    regression = LinearRegression().fit(shots_on_target, goals)
    return regression.coef_[0], regression.intercept_
