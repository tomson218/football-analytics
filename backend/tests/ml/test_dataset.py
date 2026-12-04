"""
test_dataset.py — Tests of the dataset (ml).
"""
import numpy as np
import pytest
from dataset import split_off_test, split_off_validation, to_classes

FEATURES = np.arange(1000).reshape(-1, 1)
TARGET = np.array([1, 1, 1, 0] * 250)


@pytest.mark.parametrize(('probability', 'expected'), [(0.0, 0), (0.49, 0), (0.5, 1), (1.0, 1)])
def test_to_classes_counts_the_threshold_as_positive(probability, expected):
    result = to_classes(np.array([probability])).item()

    assert result == expected


def test_split_off_test_holds_out_ten_percent():
    train_features, test_features, train_target, test_target = split_off_test(FEATURES, TARGET)

    result = (
        (len(train_features), len(test_features)),
        (len(train_target), len(test_target)),
    )
    expected = (
        (900, 100),
        (900, 100),
    )

    assert result == expected


def test_the_three_parts_never_share_a_match():
    remaining_features, test_features, remaining_target, test_target = split_off_test(FEATURES, TARGET)
    train_features, validation_features, train_target, validation_target = split_off_validation(remaining_features, remaining_target)

    parts = [set(part.ravel()) for part in (train_features, validation_features, test_features)]

    result = (
        [len(part) for part in parts],
        len(set.union(*parts)),
    )
    expected = (
        [800, 100, 100],
        1000,
    )

    assert result == expected


def test_split_keeps_the_class_proportions():
    test_target = split_off_test(FEATURES, TARGET)[3]

    result = test_target.mean()
    expected = TARGET.mean()

    assert result == expected


def test_split_is_the_same_every_time():
    first_test_features, second_test_features = (split_off_test(FEATURES, TARGET)[1] for attempt in range(2))

    result = first_test_features.tolist()
    expected = second_test_features.tolist()

    assert result == expected
