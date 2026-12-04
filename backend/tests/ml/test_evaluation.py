"""
test_evaluation.py — Tests of the evaluation (ml).
"""
import numpy as np
import pytest
from plot_training_curves import label_offsets
from testing import build_sample, choose_sample, class_names, compute_metrics, verdicts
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


def test_class_names():
    result = class_names([1, 0])
    expected = ['HomeNoLose', 'AwayWin']

    assert result == expected


def test_verdicts():
    result = verdicts(['HomeNoLose', 'AwayWin'], ['HomeNoLose', 'HomeNoLose'])
    expected = ['CORRECT', 'ERROR']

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
