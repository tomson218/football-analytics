"""
id_map.py — Read a dimension's value -> id map.
"""


def fetch_id_map(cursor, query):
    """Run a `SELECT id, value` query and map each value to its id.

    Args:
        cursor: MySQL cursor.
        query: SQL query that returns an id and a value.
    """
    cursor.execute(query)
    return {value: row_id for row_id, value in cursor.fetchall()}
