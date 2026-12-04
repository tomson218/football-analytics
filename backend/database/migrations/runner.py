"""
runner.py — Run the statements of a migration.
"""
import mysql.connector
from database.db_config import get_db_config


def run_statement(cursor, description, statement):
    """Run one statement; report a failure without stopping.

    Args:
        cursor: MySQL cursor.
        description: Name shown in the message.
        statement: SQL statement.
    """
    try:
        cursor.execute(statement)
        print(f"[+] {description}")
    except mysql.connector.Error as error:
        print(f"[-] {description}: {error}")


def run_statements(cursor, statements):
    """Run the statements one by one.

    Args:
        cursor: MySQL cursor.
        statements: (name, SQL) pairs.
    """
    for description, statement in statements:
        run_statement(cursor, description, statement)


def run_migration(statements):
    """Run (name, SQL) pairs on the data warehouse.

    Args:
        statements: (name, SQL) pairs.
    """
    connection = mysql.connector.connect(**get_db_config())
    cursor = connection.cursor()
    run_statements(cursor, statements)
    cursor.close()
    connection.close()
