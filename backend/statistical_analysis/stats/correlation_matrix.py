"""
correlation_matrix.py — Pearson correlation matrix of all numeric columns.
"""
import numpy as np
import pandas as pd


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Correlation matrix of the numeric columns (text columns are skipped)."""
    return df.select_dtypes(include=np.number).corr()
