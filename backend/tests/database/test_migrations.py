"""
test_migrations.py — Tests of the migrations (database).
"""
import mysql.connector
from database.migrations import add_checks, rename_keys_to_ids, shrink_text_columns, to_star_schema
from database.migrations.runner import run_statements
from tables import TABLES


class FailingCursor:
    """Fails on the statements that contain the word `broken`."""

    def __init__(self):
        self.executed = []

    def execute(self, statement):
        self.executed.append(statement)
        if 'broken' in statement:
            raise mysql.connector.Error('broken statement')


def test_failed_statement_is_reported_and_the_next_one_still_runs(capsys):
    cursor = FailingCursor()

    run_statements(cursor, [('first', 'broken'), ('second', 'works')])

    printed_lines = capsys.readouterr().out.splitlines()

    result = (
        cursor.executed,
        printed_lines,
    )
    expected = (
        ['broken', 'works'],
        ['[-] first: broken statement', '[+] second'],
    )

    assert result == expected


def test_every_key_column_is_renamed_to_id():
    statements = [statement for description, statement in rename_keys_to_ids.build_renames()]

    result = (
        len(statements),
        'ALTER TABLE fact_matches RENAME COLUMN home_team_key TO home_team_id' in statements,
    )
    expected = (
        13,
        True,
    )

    assert result == expected


def test_migration_adds_exactly_the_checks_of_the_tables():
    checks_of_new_tables = {
        add_checks.constraint_name(f'ALTER TABLE t ADD CONSTRAINT {text}')
        for create_statement in TABLES
        for text in create_statement.split('CONSTRAINT ')[1:]
    }
    checks_of_migration = {add_checks.constraint_name(statement) for statement in add_checks.STATEMENTS}

    result = checks_of_migration
    expected = checks_of_new_tables

    assert result == expected


def test_star_migration_fills_the_new_column_before_removing_the_old_ones():
    descriptions = [description for description, statement in to_star_schema.STATEMENTS]

    result = (
        descriptions.index('fill fact_matches.country_id') < descriptions.index('remove dim_team.country_id'),
        descriptions.index('fill fact_matches.country_id') < descriptions.index('remove dim_division.country_id'),
    )
    expected = (
        True,
        True,
    )

    assert result == expected


def test_shrink_migration_uses_the_types_of_the_tables():
    all_tables = ' '.join(' '.join(create_statement.split()) for create_statement in TABLES)

    result = [
        f'{column} {definition.split()[0]}' in all_tables
        for table, column, definition in shrink_text_columns.COLUMNS
    ]
    expected = [True] * len(shrink_text_columns.COLUMNS)

    assert result == expected
