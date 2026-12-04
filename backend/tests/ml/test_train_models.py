"""
test_train_models.py — Tests of the train models (ml).
"""
import numpy as np
from train_models import MODELS, Split, best_cv_auc, build_comparison_row, build_full_results, select_features, sorted_importance, to_native
from common.constants import FEATURE_COLUMNS_BASE

MODEL_RESULT = {
    'model_name': 'Base', 'features_count': 2, 'features': ['OddHome', 'OddAway'], 'cv_auc_mean': 0.74, 'cv_auc_std': 0.01,
    'training_time_sec': 1.234,
    'validation_metrics': {'AUC': 0.75, 'Accuracy': 0.73, 'Precision': 0.76, 'Recall': 0.88, 'Logloss': 0.53},
    'test_metrics': {'AUC': 0.71636, 'Accuracy': 0.715, 'F1': 0.8, 'Logloss': 0.56},
}


def test_best_cv_auc_returns_the_deviation_of_the_best_iteration():
    result = best_cv_auc({'test-AUC-mean': [0.6, 0.8, 0.7], 'test-AUC-std': [0.1, 0.2, 0.3]})
    expected = (0.8, 0.2)

    assert result == expected


def test_sorted_importance_puts_the_most_important_first():
    result = sorted_importance({'OddHome': 10, 'MaxAway': 30, 'OddAway': 20})
    expected = [('MaxAway', 30), ('OddAway', 20), ('OddHome', 10)]

    assert result == expected


def test_to_native_converts_numpy_numbers():
    result = (
        type(to_native(np.int64(3))),
        type(to_native(np.float64(0.5))),
        to_native('Logloss'),
    )
    expected = (
        int,
        float,
        'Logloss',
    )

    assert result == expected


def test_select_features_follows_the_given_order():
    row = np.arange(len(FEATURE_COLUMNS_BASE)).reshape(1, -1)
    splits = {'train': Split(row, np.array([1]))}

    selected = select_features(splits, ['OddHome', 'HomeElo'])

    result = (
        selected['train'].features.tolist(),
        selected['train'].target.tolist(),
    )
    expected = (
        [[FEATURE_COLUMNS_BASE.index('OddHome'), FEATURE_COLUMNS_BASE.index('HomeElo')]],
        [1],
    )

    assert result == expected


def test_comparison_row_is_rounded():
    row = build_comparison_row(MODEL_RESULT)

    result = (
        row['Test AUC'],
        row['Feature List'],
        row['Training Time (s)'],
    )
    expected = (
        '0.7164',
        'OddHome, OddAway',
        '1.23',
    )

    assert result == expected


def test_full_results_have_a_summary_of_every_model():
    results = build_full_results([MODEL_RESULT, MODEL_RESULT, MODEL_RESULT])

    result = (
        set(results['summary']),
        results['summary']['six_feature_model']['test_auc'],
        'features' in results['summary']['base_model'],
    )
    expected = (
        {'base_model', 'ten_feature_model', 'six_feature_model'},
        0.71636,
        False,
    )

    assert result == expected


def test_every_model_is_saved_to_a_different_file():
    suffixes = [model.file_suffix for model in MODELS]

    result = len(set(suffixes)) == len(suffixes) == 3
    expected = True

    assert result is expected
