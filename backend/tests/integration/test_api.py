"""
test_api.py — Tests of the endpoints that read the test database (integration).
"""
import pytest
from fastapi.testclient import TestClient
from api.main import app

pytestmark = pytest.mark.integration

client = TestClient(app)


def test_data_stats_describe_the_warehouse(warehouse):
    response = client.get('/predict/data-stats')

    result = (response.status_code, response.json())
    expected = (200, {'total_matches': 4, 'total_leagues': 3, 'season_start': '2020/21', 'season_end': '2021/22'})

    assert result == expected
