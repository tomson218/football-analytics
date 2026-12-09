"""
descriptive_values.py — Descriptive statistics of the numeric columns.
"""
import pandas as pd


def calculate_values(df: pd.DataFrame) -> pd.DataFrame:
    """Min, max, mean, std, median, Q1, Q3 and the 0.1 / 0.9 quantiles of every numeric column."""
    numeric = df.select_dtypes(include='number')
    return pd.DataFrame({
        'Minimum': numeric.min(),
        'Maximum': numeric.max(),
        'Mean': numeric.mean(),
        'Std': numeric.std(),
        'Median': numeric.median(),
        'Quartile Q1': numeric.quantile(0.25),
        'Quartile Q3': numeric.quantile(0.75),
        'Quantile_0.1': numeric.quantile(0.1),
        'Quantile_0.9': numeric.quantile(0.9),
    })
