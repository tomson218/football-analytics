"""
common/columns.py — DataFrame column conversions shared by the ETL and the statistics.
"""
import pandas as pd


def convert_to_numeric(df, cols):
    """Convert columns to numbers in place; values that are not numbers become NaN.

    Args:
        df: DataFrame to change.
        cols: Names of the columns.
    """
    for col in cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')


def convert_to_int(df, cols):
    """Convert columns to integers in place.

    Args:
        df: DataFrame to change.
        cols: Names of the columns.
    """
    for col in cols:
        df[col] = df[col].astype(int)
