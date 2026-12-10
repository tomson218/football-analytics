"""
batching.py — Split rows into batches and insert them.
"""


def in_batches(rows, batch_size):
    """Yield consecutive slices of `rows` with at most `batch_size` items."""
    for first_row in range(0, len(rows), batch_size):
        yield rows[first_row:first_row + batch_size]


def insert_in_batches(connection, cursor, insert_sql, rows, batch_size):
    """Insert `rows` batch by batch, committing after each batch."""
    for batch in in_batches(rows, batch_size):
        cursor.executemany(insert_sql, batch)
        connection.commit()
