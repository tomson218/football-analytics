"""
feature_importance.py — Get feature importance percentages for the 6-feature model.
Returns importance for all 6 features used in the production model.
"""
import re
from typing import Dict
from common.constants import FEATURE_COLUMNS_6
from .load_model import get_model


def to_snake(feature_name: str) -> str:
    """Convert a CamelCase feature name to snake_case.

    Args:
        feature_name: CamelCase feature name.
    """
    return re.sub(r'(?<!^)([A-Z])', r'_\1', feature_name).lower()


def get_feature_importance() -> Dict[str, float]:
    """
    Return feature importance percentages for the 6 features
    used in the production model (HomeNoLose prediction).
    All 6 features are provided by the user: 5 odds and the Asian Handicap (HandiSize).
    """
    importance_values = get_model().get_feature_importance()
    importance_total = importance_values.sum()
    return {
        to_snake(feature_name): round(float(importance_value) / importance_total * 100, 1)
        for feature_name, importance_value in zip(FEATURE_COLUMNS_6, importance_values)
    }
