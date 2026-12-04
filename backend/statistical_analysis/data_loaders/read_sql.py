"""
read_sql.py — Execute a SQL query and return a DataFrame.
"""
import mysql.connector
import pandas as pd
from database.db_config import get_db_config


def read_sql_to_dataframe(query: str) -> pd.DataFrame:
    """
    Execute a SQL query against the data warehouse and return a DataFrame.
    The connection is automatically closed after the query.

    Args:
        query: SQL query.
    """
    dw_config = get_db_config()
    connection = mysql.connector.connect(**dw_config)
    dataframe = pd.read_sql(query, connection)
    connection.close()
    return dataframe
