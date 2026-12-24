"""
predict.py — Predict the probability that the home team will not lose.
Uses the 6-feature model: 5 bookmaker odds + the Asian Handicap (HandiSize).
CatBoost works on the raw values, so there is no scaler.
"""
import pandas as pd
from common.constants import FEATURE_COLUMNS_6
from .load_model import get_model


def predict_home_no_lose(features):
    """
    Predict P(home team doesn't lose) for one match.

    features is a dict with OddHome, OddAway, MaxHome, MaxDraw, MaxAway and HandiSize.
    Returns probability, implied_probability and is_value_bet.
    """
    # the model was trained without column names, so the order of the columns matters
    model_input = pd.DataFrame([features], columns=FEATURE_COLUMNS_6)
    probability = float(get_model().predict_proba(model_input)[0][1])

    # the stake split over a home win and a draw at the best odds breaks even at this probability;
    # odds that never pay back the stake give more than 1, so it is capped
    implied_probability = min(1 / features['MaxHome'] + 1 / features['MaxDraw'], 1.0)

    return {
        'probability': round(probability, 4),
        'implied_probability': round(implied_probability, 4),
        'is_value_bet': probability > implied_probability,
    }
