"""
linear_regression.py — Linear regression: shots on target (X) vs goals (Y), home and away together.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


def linear_regression(matches: pd.DataFrame):
    """Fit Y = a*X + b on home and away matches together and return (a, b)."""
    X = np.concatenate([matches["HomeTarget"].values, matches["AwayTarget"].values]).reshape(-1, 1)
    y = np.concatenate([matches["FTHome"].values, matches["FTAway"].values])
    regression = LinearRegression().fit(X, y)
    return regression.coef_[0], regression.intercept_
