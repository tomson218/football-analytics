"""
feature_importance.py — Feature importance (in %) of the 6-feature model.
"""
import re
from common.constants import FEATURE_COLUMNS_6
from .load_model import get_model


def to_snake(name):
    """OddHome -> odd_home"""
    return re.sub(r'(?<!^)([A-Z])', r'_\1', name).lower()


def get_feature_importance():
    """Return the importance of the 6 features in percent, with snake_case names like in the API."""
    values = get_model().get_feature_importance()
    total = values.sum()
    importance = {}
    for name, value in zip(FEATURE_COLUMNS_6, values):
        importance[to_snake(name)] = round(float(value) / total * 100, 1)
    return importance
