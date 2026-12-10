"""
conftest.py — Stand-ins for the database shared by the tests.
"""
import pytest


class RecordingCursor:
    """Remembers the executed statements and returns prepared rows."""

    def __init__(self):
        self.executed = []
        self.inserted_rows = []
        self.rows_to_return = []
        self.lastrowid = 0

    def execute(self, statement, parameters=None):
        self.executed.append((statement, parameters))
        self.lastrowid += 1

    def executemany(self, statement, rows):
        self.executed.append((statement, None))
        self.inserted_rows.append(list(rows))

    def fetchall(self):
        return self.rows_to_return


class RecordingConnection:
    """Counts the commits."""

    def __init__(self):
        self.commit_count = 0

    def commit(self):
        self.commit_count += 1


@pytest.fixture
def cursor():
    return RecordingCursor()


@pytest.fixture
def connection():
    return RecordingConnection()
