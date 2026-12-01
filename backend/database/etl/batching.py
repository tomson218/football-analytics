"""
batching.py — Split rows into batches and insert them.
"""


def in_batches(rows, batch_size):
    """Yield consecutive slices of `rows` with at most `batch_size` items.

    Args:
        rows: Rows or DataFrame to split.
        batch_size: Maximum number of rows in one batch.
    """
    for start in range(0, len(rows), batch_size):
        yield rows[start:start + batch_size]


def insert_in_batches(cnx, cursor, sql, rows, batch_size):
    """Insert `rows` batch by batch, committing after each batch.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        sql: INSERT statement.
        rows: Rows to insert.
        batch_size: Maximum number of rows in one batch.
    """
    for batch in in_batches(rows, batch_size):
        cursor.executemany(sql, batch)
        cnx.commit()
