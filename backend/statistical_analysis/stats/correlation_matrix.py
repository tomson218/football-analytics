"""
correlation_matrix.py — Pearson correlation matrix for all numeric variables.
"""
import numpy as np
import pandas as pd


def correlation_matrix(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates and returns Pearson correlation matrix for all
    numeric variables in DataFrame.

    Args:
        dataframe: DataFrame with numeric columns.
    """
    numeric_columns = dataframe.select_dtypes(include=np.number)
    correlations = numeric_columns.corr()
    return correlations
