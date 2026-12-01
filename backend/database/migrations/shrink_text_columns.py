"""
shrink_text_columns.py — Size the text columns with a fixed set of values to their longest value.
New databases do not need it: the tables in tables/ already use these types.
MySQL refuses a change that would cut off an existing value, so no data is lost.

Run once from the backend/ directory:
    python -m database.migrations.shrink_text_columns
"""
from database.migrations.runner import run_migration

# Table, column and new definition
COLUMNS = [
    ("dim_date", "day_name", "VARCHAR(9) NOT NULL"),
    ("dim_date", "month_name", "VARCHAR(9) NOT NULL"),
    ("dim_date", "season_name", "CHAR(7)"),
    ("dim_season", "season_name", "CHAR(7) NOT NULL"),
    ("dim_division", "division_code", "VARCHAR(3) NOT NULL"),
    ("dim_division", "country_code", "CHAR(3)"),
    ("dim_team", "country_code", "CHAR(3)"),
    ("dim_country", "country_code", "CHAR(3) NOT NULL"),
]


def build_change(table, column, definition):
    """Return the (name, SQL) pair that changes one column.

    Args:
        table: Table name.
        column: Column name.
        definition: New type of the column, with NOT NULL if it is required.
    """
    return f"{table}.{column}: {definition}", f"ALTER TABLE {table} MODIFY COLUMN {column} {definition}"


if __name__ == "__main__":
    run_migration([build_change(*column) for column in COLUMNS])
