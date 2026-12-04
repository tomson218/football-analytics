"""
fetch_dataframe.py — Run a query and return the result as a DataFrame.
"""
import pandas as pd


def fetch_dataframe(cursor, query):
    """Execute `query` and return all rows as a DataFrame.

    Args:
        cursor: MySQL cursor.
        query: SQL query.
    """
    cursor.execute(query)
    return pd.DataFrame(cursor.fetchall(), columns=[desc[0] for desc in cursor.description])
