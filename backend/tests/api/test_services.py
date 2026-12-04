"""
test_services.py — Tests of the services (api).
"""
import pytest
from api.services.prediction import predict
from api.services.prediction.feature_importance import to_snake


@pytest.mark.parametrize(('feature_name', 'expected'), [('OddHome', 'odd_home'), ('HandiSize', 'handi_size'), ('Over', 'over')])
def test_to_snake(feature_name, expected):
    result = to_snake(feature_name)

    assert result == expected


@pytest.mark.parametrize(('odds', 'expected'), [(2.0, 0.5), (1.25, 0.8), (4.0, 0.25)])
def test_implied_probability(odds, expected):
    result = predict.implied_probability(odds)

    assert result == expected


@pytest.mark.parametrize(('model_probability', 'odds_probability', 'expected'), [(0.6, 0.5, True), (0.5, 0.5, False), (0.4, 0.5, False)])
def test_is_value_bet(model_probability, odds_probability, expected):
    result = predict.is_value_bet(model_probability, odds_probability)

    assert result is expected


def test_features_reach_the_model_in_training_order(monkeypatch):
    received = []

    class RecordingModel:
        def predict_proba(self, model_input):
            received.append(model_input)
            return [[0.3, 0.7]]

    monkeypatch.setattr(predict, 'get_model', RecordingModel)
    features_in_wrong_order = {'MaxDraw': 6, 'MaxHome': 5, 'HandiSize': 4, 'MaxAway': 3, 'OddAway': 2, 'OddHome': 1}

    result = (
        predict.predict_probability(features_in_wrong_order),
        received[0].values.tolist(),
    )
    expected = (
        0.7,
        [[1, 2, 3, 4, 5, 6]],
    )

    assert result == expected
