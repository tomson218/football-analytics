"""
predict.py — Predict the probability that the home team will not lose.
Uses the 6-feature model — 5 bookmaker odds + the Asian Handicap (HandiSize).
CatBoost works with raw data — no scaler is needed.
"""
import pandas as pd
from typing import Dict, Any
from common.constants import FEATURE_COLS_6
from .load_model import get_model


def predict_probability(features: Dict[str, float]) -> float:
    """Return the model's P(HomeNoLose).

    Args:
        features: Values of the 6 model features by name.
    """
    X = pd.DataFrame([features], columns=FEATURE_COLS_6)
    return float(get_model().predict_proba(X)[0][1])


def implied_probability(odds: float) -> float:
    """Return the probability implied by the odds (the API guarantees odds >= 1.04).

    Args:
        odds: Bookmaker odds.
    """
    return 1.0 / odds


def is_value_bet(probability: float, implied: float) -> bool:
    """Tell whether the model gives a higher probability than the odds imply.

    Args:
        probability: Probability predicted by the model.
        implied: Probability implied by the odds.
    """
    return probability > implied


def predict_home_no_lose(features: Dict[str, float]) -> Dict[str, Any]:
    """
    Predict the probability that the home team will not lose.

    Args:
        features: Dictionary with the 6 model features:
            OddHome, OddAway, MaxHome, MaxDraw, MaxAway, HandiSize

    Returns:
        Dictionary with: probability (float), implied_probability (float), is_value_bet (bool)
    """
    probability = predict_probability(features)
    implied = implied_probability(features['OddHome'])

    return {
        'probability': round(probability, 4),
        'implied_probability': round(implied, 4),
        'is_value_bet': is_value_bet(probability, implied),
    }
