"""
dataset.py — Loading the data and splitting it into train / validation / test.
It also adds backend/ to sys.path, so import it before common/ in the scripts.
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
    """Return all 25 features as a numpy array (columns in FEATURE_COLUMNS_BASE order)."""
    return load_matches()[FEATURE_COLUMNS_BASE].values


def load_target():
    """Return the HomeNoLose target as a numpy array."""
    return pd.read_csv(TARGET_CSV_PATH)["HomeNoLose"].values


def split_off_test(features, target):
    """Take 10% of the data out for the test set (stratified)."""
    return train_test_split(features, target, test_size=TEST_SIZE, stratify=target, random_state=RANDOM_STATE)


def split_off_validation(features, target):
    """Take 1/9 of what is left (10% of all data) for the validation set."""
    return train_test_split(features, target, test_size=VALIDATION_SIZE, stratify=target, random_state=RANDOM_STATE)


def to_classes(probabilities):
    """Turn probabilities into 0/1 classes using the threshold."""
    return (probabilities >= CLASSIFICATION_THRESHOLD).astype(int)
