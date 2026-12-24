"""
conftest.py — A warehouse in the test database (test-db service), filled by the ETL from the CSV files in data/.
"""
import os
import shutil
import mysql.connector
import pytest
import etl_raw_to_dw
import main_dw_db
from common.constants import TEST_DB_NAME, TEST_DB_PORT
from db_config import get_db_config, get_db_host

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')


@pytest.fixture(scope='session')
def raw_csv_dir(tmp_path_factory):
    # a copy, so that a test can check that the ETL leaves its input files unchanged
    return shutil.copytree(DATA_DIR, tmp_path_factory.mktemp('raw'), dirs_exist_ok=True)


@pytest.fixture(scope='session')
def warehouse(raw_csv_dir, tmp_path_factory):
    with pytest.MonkeyPatch.context() as monkeypatch:
        # user and password stay as in .env, the test database runs with the same root password
        monkeypatch.setenv('YOUR_HOST', '127.0.0.1')
        monkeypatch.setenv('YOUR_PORT', str(TEST_DB_PORT))
        monkeypatch.setenv('YOUR_DB_NAME', TEST_DB_NAME)

        with mysql.connector.connect(**get_db_host()) as connection, connection.cursor() as cursor:
            cursor.execute(f'DROP DATABASE IF EXISTS {TEST_DB_NAME}')
        main_dw_db.main()
        etl_raw_to_dw.main(raw_csv_dir, tmp_path_factory.mktemp('clean'))

        with mysql.connector.connect(**get_db_config()) as connection:
            yield connection
