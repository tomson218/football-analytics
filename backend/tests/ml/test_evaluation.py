"""
test_evaluation.py — Tests of the evaluation (ml).
"""
import numpy as np
import pandas as pd
import pytest
from plot_training_curves import label_offsets
from testing import bookmaker_probabilities, build_sample, choose_sample, class_names, compute_baselines, compute_metrics
from common.constants import FEATURE_COLUMNS_BASE


def test_compute_metrics_of_perfect_predictions():
    metrics = compute_metrics(np.array([1, 0, 1]), np.array([0.9, 0.1, 0.8]))

    result = metrics['accuracy'] == metrics['f1'] == metrics['auc'] == 1
    expected = True

    assert result is expected


def test_compute_metrics_of_useless_predictions():
    result = compute_metrics(np.array([1, 0]), np.array([0.5, 0.5]))['auc']
    expected = 0.5

    assert result == expected


def build_features(odds):
    """Feature rows with the given (OddHome, OddDraw, OddAway); the other features are 0."""
    matches = pd.DataFrame(0.0, index=range(len(odds)), columns=FEATURE_COLUMNS_BASE)
    matches[['OddHome', 'OddDraw', 'OddAway']] = odds
    return matches.values


def test_bookmaker_probability_leaves_out_the_margin():
    # implied 0.6 + 0.3 + 0.3 = 1.2, so the away win gets 0.3 / 1.2
    result = bookmaker_probabilities(build_features([(1 / 0.6, 1 / 0.3, 1 / 0.3)])).tolist()
    expected = pytest.approx([0.75])

    assert result == expected


def test_baselines_separate_the_odds_from_a_constant():
    features = build_features([(1.2, 7.0, 15.0), (9.0, 5.0, 1.3)])

    baselines = compute_baselines(features, np.array([1, 1, 0]), np.array([1, 0]))
    result = {name: metrics['auc'] for name, metrics in baselines.items()}
    expected = {'constant': 0.5, 'bookmaker': 1.0}

    assert result == expected


def test_class_names():
    result = class_names([1, 0])
    expected = ['HomeNoLose', 'AwayWin']

    assert result == expected


def test_choose_sample_is_repeatable_and_has_no_duplicates():
    chosen_rows = choose_sample(100)

    result = (
        chosen_rows.tolist(),
        len(set(chosen_rows)),
    )
    expected = (
        choose_sample(100).tolist(),
        20,
    )

    assert result == expected


def test_sample_is_numbered_from_one():
    test_features = np.ones((30, len(FEATURE_COLUMNS_BASE)))

    sample_matches = build_sample(test_features, np.ones(30), np.full(30, 0.9))

    result = (
        sample_matches.index.tolist(),
        set(sample_matches['VERDICT']),
    )
    expected = (
        list(range(1, 21)),
        {'CORRECT'},
    )

    assert result == expected


@pytest.mark.parametrize(('train_end', 'validation_end', 'expected'), [
    (0.500, 0.505, (-6, 6)), (0.505, 0.500, (6, -6)), (0.5, 0.6, (0, 0)),
])
def test_close_labels_of_the_training_curves_are_spread_apart(train_end, validation_end, expected):
    result = label_offsets(train_end, validation_end)

    assert result == expected
