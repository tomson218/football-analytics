"""
test_endpoints.py — Tests of the endpoints (api).
"""
import pytest
from fastapi.testclient import TestClient
from api.main import app
from api.services.prediction import data_stats as data_stats_service

VALID_ODDS = {'odd_home': 1.85, 'odd_away': 4.2, 'max_home': 1.92, 'max_draw': 3.6, 'max_away': 4.4, 'handi_size': -0.5}
LIMITS = {
    'odd_home': (1.04, 26.13), 'odd_away': (1.08, 41.22), 'max_home': (1.06, 35.0),
    'max_draw': (2.2, 24.0), 'max_away': (1.1, 65.0), 'handi_size': (-3.5, 2.8),
}

client = TestClient(app)


def request_prediction(**changes):
    return client.post('/predict/home-no-lose', json={**VALID_ODDS, **changes})


def test_prediction_returns_probabilities():
    response = request_prediction()

    prediction = response.json()

    result = (
        response.status_code,
        set(prediction),
        0 <= prediction['probability'] <= 1,
    )
    expected = (
        200,
        {'probability', 'implied_probability', 'is_value_bet'},
        True,
    )

    assert result == expected


def test_strong_favourite_is_less_likely_to_lose_than_an_underdog():
    favourite = request_prediction(odd_home=1.1, odd_away=20, max_home=1.12, max_draw=9, max_away=25, handi_size=-2)
    underdog = request_prediction(odd_home=12, odd_away=1.2, max_home=13, max_draw=7, max_away=1.25, handi_size=1.75)

    result = favourite.json()['probability'] > underdog.json()['probability']
    expected = True

    assert result is expected


@pytest.mark.parametrize('field', LIMITS)
def test_limits_of_a_field_are_allowed(field):
    result = [request_prediction(**{field: limit}).status_code for limit in LIMITS[field]]
    expected = [200, 200]

    assert result == expected


@pytest.mark.parametrize('field', LIMITS)
def test_values_outside_the_limits_are_rejected(field):
    minimum, maximum = LIMITS[field]

    responses = [request_prediction(**{field: odds}) for odds in (minimum - 0.01, maximum + 0.01)]

    result = [(response.status_code, response.json()['detail'][0]['loc']) for response in responses]
    expected = [(422, ['body', field])] * 2

    assert result == expected


@pytest.mark.parametrize('field', LIMITS)
def test_missing_field_is_rejected(field):
    odds = {name: value for name, value in VALID_ODDS.items() if name != field}

    result = client.post('/predict/home-no-lose', json=odds).status_code
    expected = 422

    assert result == expected


def test_text_instead_of_a_number_is_rejected():
    result = request_prediction(odd_home='cheap').status_code
    expected = 422

    assert result == expected


def test_feature_importance_adds_up_to_one_hundred_percent():
    importance = client.get('/predict/feature-importance').json()

    result = (
        set(importance),
        sum(importance.values()),
    )
    expected = (
        set(VALID_ODDS),
        pytest.approx(100, abs=0.5),
    )

    assert result == expected


def test_model_metrics_describe_the_production_model():
    metrics = client.get('/predict/model-metrics').json()

    result = (
        metrics['features_count'],
        0.5 < metrics['test_auc'] < 1,
    )
    expected = (
        6,
        True,
    )

    assert result == expected


def test_models_comparison_has_three_models():
    models = client.get('/predict/models-comparison').json()['models']

    result = [model['features_count'] for model in models]
    expected = [25, 10, 6]

    assert result == expected


def test_data_stats_come_from_the_database(monkeypatch):
    data_stats = {'total_matches': 8621, 'total_leagues': 5, 'season_start': '2020/21', 'season_end': '2024/25'}
    monkeypatch.setattr(data_stats_service, 'get_data_stats', lambda: data_stats)

    result = client.get('/predict/data-stats').json()
    expected = data_stats

    assert result == expected


def test_unexpected_error_is_returned_as_http_500(monkeypatch):
    def fail():
        raise ConnectionError('database is down')

    monkeypatch.setattr(data_stats_service, 'get_data_stats', fail)

    response = client.get('/predict/data-stats')

    result = (
        response.status_code,
        response.json(),
    )
    expected = (
        500,
        {'detail': 'database is down'},
    )

    assert result == expected


def test_only_the_frontend_may_call_the_api_from_a_browser():
    allowed = client.get('/predict/model-metrics', headers={'Origin': 'http://localhost:5173'})
    foreign = client.get('/predict/model-metrics', headers={'Origin': 'http://example.com'})

    result = (
        allowed.headers['access-control-allow-origin'],
        'access-control-allow-origin' in foreign.headers,
    )
    expected = (
        'http://localhost:5173',
        False,
    )

    assert result == expected
