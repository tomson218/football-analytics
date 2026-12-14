"""
test_etl.py — Tests of the ETL against the test database (integration).
"""
import os
from decimal import Decimal
import pandas as pd
import pytest
from common.constants import DIMENSION_TABLES, FACT_TABLES, RAW_TABLES

pytestmark = pytest.mark.integration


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


def test_raw_export_keeps_only_top_league_matches_in_the_date_range(warehouse, raw_csv_dir):
    result = pd.read_csv(os.path.join(raw_csv_dir, 'raw_Matches.csv'))['id'].tolist()
    expected = [1, 2, 3, 4]

    assert result == expected
