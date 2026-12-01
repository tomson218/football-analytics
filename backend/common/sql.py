"""
common/sql.py — Format Python values for SQL statements.
"""


def to_sql_literal(value):
    """Format one value for SQL: strings are quoted, numbers are not.

    Args:
        value: String or number.
    """
    return f"'{value}'" if isinstance(value, str) else str(value)


def to_sql_list(values):
    """Format values for an SQL IN (...) list, e.g. ['H', 'D'] -> 'H', 'D'.

    Args:
        values: Values of the list.
    """
    return ', '.join(to_sql_literal(value) for value in values)
