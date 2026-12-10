"""
load_model.py — Load the 6-feature CatBoost model (only once, then it's cached).
"""
import os
from functools import lru_cache
import catboost
from common.constants import MODELS_DIR

MODEL_PATH = os.path.join(MODELS_DIR, 'catboost_6feat.cbm')


@lru_cache(maxsize=1)
def get_model():
    """Load the model on the first call and return the same one after that."""
    model = catboost.CatBoostClassifier()
    model.load_model(MODEL_PATH)
    return model
