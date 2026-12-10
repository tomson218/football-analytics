"""
test_batching.py — Tests of the batching (etl).
"""
import pytest
from batching import in_batches, insert_in_batches


@pytest.mark.parametrize(('rows', 'expected'), [
    ([], []),
    ([1], [[1]]),
    ([1, 2, 3, 4], [[1, 2], [3, 4]]),
    ([1, 2, 3, 4, 5], [[1, 2], [3, 4], [5]]),
])
def test_in_batches_limits_the_batch_size(rows, expected):
    result = list(in_batches(rows, batch_size=2))

    assert result == expected


def test_insert_in_batches_commits_after_each_batch(connection, cursor):
    insert_in_batches(connection, cursor, 'INSERT', [1, 2, 3], batch_size=2)

    result = (
        cursor.inserted_rows,
        connection.commit_count,
    )
    expected = (
        [[1, 2], [3]],
        2,
    )

    assert result == expected
