"""
common/columns.py — DataFrame column conversions shared by the ETL and the statistics.
"""
import pandas as pd


def convert_to_numeric(dataframe, columns):
    """Convert columns to numbers in place; values that are not numbers become NaN.

    Args:
        dataframe: DataFrame to change.
        columns: Names of the columns.
    """
    for column in columns:
        dataframe[column] = pd.to_numeric(dataframe[column], errors='coerce')


def convert_to_int(dataframe, columns):
    """Convert columns to integers in place.

    Args:
        dataframe: DataFrame to change.
        columns: Names of the columns.
    """
    for column in columns:
        dataframe[column] = dataframe[column].astype(int)
