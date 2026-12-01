"""
rename_keys_to_ids.py — Rename the *_key columns to *_id in a warehouse created before the rename.
New databases do not need it: the tables in tables/ already use *_id.

Run once from the backend/ directory, then recreate the views with main_dw_db.py:
    python -m database.migrations.rename_keys_to_ids
    python database/main_dw_db.py
"""
from database.migrations.runner import run_migration

# Table -> columns to rename, without the _key suffix
COLUMNS = {
    'dim_country': ['country'],
    'dim_division': ['division', 'country'],
    'dim_team': ['team', 'country'],
    'dim_season': ['season'],
    'dim_date': ['date'],
    'fact_matches': ['match', 'date', 'home_team', 'away_team', 'division', 'season'],
}


def build_rename(table, column):
    """Return the (name, SQL) pair that renames one column.

    Args:
        table: Table name.
        column: Column name without the _key suffix.
    """
    old, new = f"{column}_key", f"{column}_id"
    return f"{table}: {old} -> {new}", f"ALTER TABLE {table} RENAME COLUMN {old} TO {new}"


def build_renames():
    """Return the (name, SQL) pairs that rename all columns."""
    return [build_rename(table, column) for table, columns in COLUMNS.items() for column in columns]


if __name__ == "__main__":
    run_migration(build_renames())
