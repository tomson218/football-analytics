"""
runner.py — Run the statements of a migration.
"""
import mysql.connector
from database.db_config import get_db_config


def run_statement(cursor, name, statement):
    """Run one statement; report a failure without stopping.

    Args:
        cursor: MySQL cursor.
        name: Name shown in the message.
        statement: SQL statement.
    """
    try:
        cursor.execute(statement)
        print(f"[+] {name}")
    except mysql.connector.Error as err:
        print(f"[-] {name}: {err}")


def run_statements(cursor, statements):
    """Run the statements one by one.

    Args:
        cursor: MySQL cursor.
        statements: (name, SQL) pairs.
    """
    for name, statement in statements:
        run_statement(cursor, name, statement)


def run_migration(statements):
    """Run (name, SQL) pairs on the data warehouse.

    Args:
        statements: (name, SQL) pairs.
    """
    cnx = mysql.connector.connect(**get_db_config())
    cursor = cnx.cursor()
    run_statements(cursor, statements)
    cursor.close()
    cnx.close()
