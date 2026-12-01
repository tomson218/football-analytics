"""
linear_regression.py — Linear regression: shots on target vs goals.
Combines home and away data.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


def stack_columns(df, home_col, away_col):
    """Return the values of the home column followed by those of the away column.

    Args:
        df: Matches.
        home_col: Column with the home team values.
        away_col: Column with the away team values.
    """
    return np.concatenate([df[home_col].values, df[away_col].values])


def linear_regression(df: pd.DataFrame):
    """
    Simple linear regression: shots on target (X) vs goals (Y).
    Combines home and away data.
    Returns coefficients (a, b) where Y = a*X + b.

    Args:
        df: Matches.
    """
    X = stack_columns(df, "HomeTarget", "AwayTarget").reshape(-1, 1)
    Y = stack_columns(df, "FTHome", "FTAway")
    model = LinearRegression().fit(X, Y)
    return model.coef_[0], model.intercept_
