"""
dataset.py — Data loading and train/validation/test split shared by the ML scripts.
Importing it also adds backend/ to the path, so import it before common/ in a script.
"""
import os
import sys
import pandas as pd
from sklearn.model_selection import train_test_split

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

from common.constants import (
    CLASSIFICATION_THRESHOLD, FEATURE_COLUMNS_BASE, MATCHES_CSV_PATH, RANDOM_STATE,
    TARGET_CSV_PATH, TEST_SIZE, VALIDATION_SIZE,
)


def load_matches():
    """Read matches_cleaned.csv."""
    return pd.read_csv(MATCHES_CSV_PATH)


def load_features():
    """Return the raw feature matrix, with columns in FEATURE_COLUMNS_BASE order."""
    return load_matches()[FEATURE_COLUMNS_BASE].values


def load_target():
    """Return the HomeNoLose target as an array."""
    return pd.read_csv(TARGET_CSV_PATH)["HomeNoLose"].values


def split_stratified(features, target, held_out_share):
    """Split the data in two, keeping the class proportions.

    Args:
        features: Feature matrix.
        target: Target values.
        held_out_share: Share of the data in the second part.
    """
    return train_test_split(features, target, test_size=held_out_share, stratify=target, random_state=RANDOM_STATE)


def split_off_test(features, target):
    """Hold out 10% of the data for testing.

    Args:
        features: Feature matrix.
        target: Target values.
    """
    return split_stratified(features, target, TEST_SIZE)


def split_off_validation(features, target):
    """Hold out 1/9 of the remaining data (10% of the total) for validation.

    Args:
        features: Feature matrix.
        target: Target values.
    """
    return split_stratified(features, target, VALIDATION_SIZE)


def to_classes(probabilities):
    """Convert probabilities to classes 0/1 with the classification threshold.

    Args:
        probabilities: Predicted probabilities of HomeNoLose.
    """
    return (probabilities >= CLASSIFICATION_THRESHOLD).astype(int)
