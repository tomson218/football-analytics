"""
test_services.py — Tests of the services (api).
"""
import pytest
from api.services.prediction import predict
from api.services.prediction.feature_importance import to_snake

FEATURES = {'OddHome': 2.0, 'OddAway': 3.0, 'MaxHome': 2.1, 'MaxDraw': 3.5, 'MaxAway': 3.2, 'HandiSize': -0.3}


class FakeModel:
    """Returns the given probability and remembers what it got."""

    def __init__(self, probability):
        self.probability = probability
        self.received = []

    def predict_proba(self, model_input):
        self.received.append(model_input)
        return [[1 - self.probability, self.probability]]


@pytest.mark.parametrize(('feature_name', 'expected'), [('OddHome', 'odd_home'), ('HandiSize', 'handi_size'), ('Over', 'over')])
def test_to_snake(feature_name, expected):
    result = to_snake(feature_name)

    assert result == expected


@pytest.mark.parametrize(('odd_home', 'expected'), [(2.0, 0.5), (1.25, 0.8), (4.0, 0.25)])
def test_implied_probability_is_one_over_the_home_odds(monkeypatch, odd_home, expected):
    monkeypatch.setattr(predict, 'get_model', lambda: FakeModel(0.7))

    result = predict.predict_home_no_lose({**FEATURES, 'OddHome': odd_home})['implied_probability']

    assert result == expected


@pytest.mark.parametrize(('probability', 'expected'), [(0.6, True), (0.5, False), (0.4, False)])
def test_value_bet_only_when_the_model_gives_more_than_the_odds(monkeypatch, probability, expected):
    monkeypatch.setattr(predict, 'get_model', lambda: FakeModel(probability))

    result = predict.predict_home_no_lose(FEATURES)['is_value_bet']

    assert result is expected


def test_features_reach_the_model_in_training_order(monkeypatch):
    model = FakeModel(0.7)
    monkeypatch.setattr(predict, 'get_model', lambda: model)
    features_in_wrong_order = {'MaxDraw': 6, 'MaxHome': 5, 'HandiSize': 4, 'MaxAway': 3, 'OddAway': 2, 'OddHome': 1}

    result = (
        predict.predict_home_no_lose(features_in_wrong_order)['probability'],
        model.received[0].values.tolist(),
    )
    expected = (
        0.7,
        [[1, 2, 3, 4, 5, 6]],
    )

    assert result == expected
