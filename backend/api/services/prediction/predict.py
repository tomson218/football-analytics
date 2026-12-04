"""
predict.py — Predict the probability that the home team will not lose.
Uses the 6-feature model — 5 bookmaker odds + the Asian Handicap (HandiSize).
CatBoost works with raw data — no scaler is needed.
"""
import pandas as pd
from typing import Dict, Any
from common.constants import FEATURE_COLUMNS_6
from .load_model import get_model


def predict_probability(features: Dict[str, float]) -> float:
    """Return the model's P(HomeNoLose).

    Args:
        features: Values of the 6 model features by name.
    """
    model_input = pd.DataFrame([features], columns=FEATURE_COLUMNS_6)
    return float(get_model().predict_proba(model_input)[0][1])


def implied_probability(odds: float) -> float:
    """Return the probability implied by the odds (the API guarantees odds >= 1.04).

    Args:
        odds: Bookmaker odds.
    """
    return 1.0 / odds


def is_value_bet(model_probability: float, odds_probability: float) -> bool:
    """Tell whether the model gives a higher probability than the odds imply.

    Args:
        model_probability: Probability predicted by the model.
        odds_probability: Probability implied by the odds.
    """
    return model_probability > odds_probability


def predict_home_no_lose(features: Dict[str, float]) -> Dict[str, Any]:
    """
    Predict the probability that the home team will not lose.

    Args:
        features: Dictionary with the 6 model features:
            OddHome, OddAway, MaxHome, MaxDraw, MaxAway, HandiSize

    Returns:
        Dictionary with: probability (float), implied_probability (float), is_value_bet (bool)
    """
    model_probability = predict_probability(features)
    odds_probability = implied_probability(features['OddHome'])

    return {
        'probability': round(model_probability, 4),
        'implied_probability': round(odds_probability, 4),
        'is_value_bet': is_value_bet(model_probability, odds_probability),
    }
