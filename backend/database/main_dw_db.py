"""
main_dw_db.py — Orchestrator that creates the data warehouse schema
in the football_dw database.

Imports table definitions from `tables/` and views from `views/`,
then executes them on the MySQL server.
"""
import mysql.connector
import os
import sys

# Add backend/ and database/ to path to import common/, tables/ and views/ packages
database_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(database_dir))
sys.path.insert(0, database_dir)
from common.constants import DB_NAME
from db_config import get_db_host
from tables import TABLES
from views import VIEWS


def create_database(cursor):
    """Create the data warehouse database if it doesn't exist and select it.

    Args:
        cursor: MySQL cursor.
    """
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
    cursor.execute(f"USE {DB_NAME};")
    print(f"Data warehouse database '{DB_NAME}' is ready.")


def create_object(cursor, object_type, position, create_sql):
    """Create one table or view; report a failure without stopping.

    Args:
        cursor: MySQL cursor.
        object_type: What is created: "table" or "view".
        position: Position in the list, shown in the message.
        create_sql: SQL statement that creates the object.
    """
    try:
        cursor.execute(create_sql)
        print(f"[+] {object_type.capitalize()} {position} created successfully.")
    except mysql.connector.Error as error:
        print(f"[-] Error creating {object_type} {position}: {error}")


def create_objects(cursor, object_type, create_statements):
    """Create all tables or all views.

    Args:
        cursor: MySQL cursor.
        object_type: What is created: "table" or "view".
        create_statements: SQL statements.
    """
    for position, create_sql in enumerate(create_statements, 1):
        create_object(cursor, object_type, position, create_sql)


def create_schema(cursor):
    """Create the database with its tables and views.

    Args:
        cursor: MySQL cursor.
    """
    create_database(cursor)
    create_objects(cursor, "table", TABLES)
    create_objects(cursor, "view", VIEWS)


def main():
    """Connect to the server and create the warehouse schema."""
    # Connect to the server without selecting a database, to create it first
    connection = mysql.connector.connect(**get_db_host())
    cursor = connection.cursor()
    create_schema(cursor)
    connection.commit()
    cursor.close()
    connection.close()
    print(f"\nData warehouse schema initialized: {len(TABLES)} tables and {len(VIEWS)} views in {DB_NAME}!")


if __name__ == "__main__":
    main()
