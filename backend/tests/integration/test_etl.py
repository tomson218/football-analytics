"""
test_etl.py — Tests of the ETL against the test database (integration).
"""
from decimal import Decimal
from pathlib import Path
import pytest
from common.constants import DIMENSION_TABLES, FACT_TABLES, RAW_TABLES

pytestmark = pytest.mark.integration

DATA_DIR = Path(__file__).parent / 'data'


def fetch_rows(connection, query):
    with connection.cursor() as cursor:
        cursor.execute(query)
        return cursor.fetchall()


def test_etl_fills_every_table(warehouse):
    result = {
        table: fetch_rows(warehouse, f'SELECT COUNT(*) AS records FROM {table} AS t')[0][0]
        for table in RAW_TABLES + DIMENSION_TABLES + FACT_TABLES
    }
    expected = {
        'raw_eloRatings': 4,
        'raw_Matches': 4,
        'dim_country': 5,
        'dim_division': 3,
        'dim_team': 9,
        'dim_season': 2,
        'dim_date': 533,
        'fact_matches': 4,
    }

    assert result == expected


def test_facts_link_to_their_teams_and_leagues(warehouse):
    result = fetch_rows(
        warehouse,
        'SELECT v.Division, v.HomeTeam, v.AwayTeam, v.FTResult FROM v_matches_enriched AS v '
        'ORDER BY v.Division, v.HomeTeam',
    )
    expected = [
        ('D1', 'Bayern Munich', 'Dortmund', 'D'),
        ('I1', 'Atalanta', 'Inter', 'A'),
        ('I1', 'Brescia', 'Sampdoria', 'D'),
        ('SP1', 'Barcelona', 'Getafe', 'A'),
    ]

    assert result == expected


def test_team_keeps_its_latest_elo_rating(warehouse):
    result = fetch_rows(warehouse, "SELECT t.current_elo FROM dim_team AS t WHERE t.name = 'Inter'")
    expected = [(Decimal('1804.70'),)]

    assert result == expected


def test_only_top_league_matches_in_the_date_range_are_loaded(warehouse):
    result = fetch_rows(warehouse, 'SELECT rm.id FROM raw_Matches AS rm ORDER BY rm.id')
    expected = [(1,), (2,), (3,), (4,)]

    assert result == expected


def test_etl_does_not_change_its_input_files(warehouse, raw_csv_dir):
    result = [(raw_csv_dir / name).read_bytes() for name in ('raw_Matches.csv', 'raw_eloRatings.csv')]
    expected = [(DATA_DIR / name).read_bytes() for name in ('raw_Matches.csv', 'raw_eloRatings.csv')]

    assert result == expected
