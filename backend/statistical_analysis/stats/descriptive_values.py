"""
descriptive_values.py — Descriptive statistics for numeric columns.
Min, max, mean, std, median, quartiles, quantiles.
"""
import pandas as pd


def calculate_values(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates descriptive statistics for all numeric columns:
    min, max, mean, std, median, Q1, Q3, quantiles 0.1 and 0.9.

    Args:
        dataframe: DataFrame with numeric columns.
    """
    numeric_columns = dataframe.select_dtypes(include='number').columns

    statistics = pd.DataFrame({
        'Minimum': dataframe[numeric_columns].min(),
        'Maximum': dataframe[numeric_columns].max(),
        'Mean': dataframe[numeric_columns].mean(),
        'Std': dataframe[numeric_columns].std(),
        'Median': dataframe[numeric_columns].median(),
        'Quartile Q1': dataframe[numeric_columns].quantile(0.25),
        'Quartile Q3': dataframe[numeric_columns].quantile(0.75),
        'Quantile_0.1': dataframe[numeric_columns].quantile(0.1),
        'Quantile_0.9': dataframe[numeric_columns].quantile(0.9)
    })

    return statistics
