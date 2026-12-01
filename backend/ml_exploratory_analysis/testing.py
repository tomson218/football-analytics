"""
testing.py — Evaluate CatBoost model on test set.
Load model + test data, calculate metrics (Accuracy, F1, ROC AUC, LogLoss),
confusion matrix (seaborn heatmap) and 20 sample matches with predictions.

Uses the base model (25 features).

Export:
  - results/sample_matches_test.csv — 20 matches with predictions
  - results/confusion_matrix.png — confusion matrix
  - results/binary_results.json — full results (test + CV + validation)
"""
import json
import os
import matplotlib
matplotlib.use('Agg')  # No GUI — save to file
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from catboost import CatBoostClassifier
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix, roc_auc_score, log_loss
from dataset import load_features, load_target, split_off_test, to_classes
from common.constants import (
    CLASS_LABELS, FEATURE_COLS_BASE, MODEL_COMPARISON_PATH, MODELS_DIR, RANDOM_STATE, RESULTS_DIR, SAMPLE_SIZE,
)
from reporting import print_header, save_json


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------
def load_model():
    """Load the base model (25 features)."""
    model = CatBoostClassifier()
    model_path = os.path.join(MODELS_DIR, "catboost_base.cbm")
    model.load_model(model_path)
    print(f"Model loaded from {model_path}")
    return model


def load_test_data():
    """Return the same test split as train_models.py."""
    _, X_test, _, y_test = split_off_test(load_features(), load_target())
    return X_test, y_test


def load_training_results():
    """Return the training results of the base model."""
    with open(MODEL_COMPARISON_PATH, "r") as f:
        return json.load(f)["comparison"][0]


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------
def compute_metrics(y_test, probabilities):
    """Return accuracy, F1, AUC and log loss.

    Args:
        y_test: True classes of the test set.
        probabilities: Predicted probabilities of HomeNoLose.
    """
    predictions = to_classes(probabilities)
    return {
        "accuracy": float(accuracy_score(y_test, predictions)),
        "f1": float(f1_score(y_test, predictions)),
        "auc": float(roc_auc_score(y_test, probabilities)),
        "logloss": float(log_loss(y_test, probabilities)),
    }


def print_metrics(metrics):
    """Print the test metrics.

    Args:
        metrics: Map of metric names to values.
    """
    print()
    print_header("TESTING RESULTS", 40)
    print(f"Accuracy : {metrics['accuracy']:.4f}")
    print(f"F1-score : {metrics['f1']:.4f}")
    print(f"ROC AUC  : {metrics['auc']:.4f}")
    print(f"LogLoss   : {metrics['logloss']:.4f}")


# ---------------------------------------------------------------------------
# Confusion matrix
# ---------------------------------------------------------------------------
def draw_confusion_matrix(matrix, auc):
    """Draw the confusion matrix as a heatmap.

    Args:
        matrix: Confusion matrix.
        auc: Test AUC shown in the title.
    """
    plt.figure(figsize=(7, 6))
    sns.heatmap(
        matrix, annot=True, fmt='d', cmap='Blues',
        xticklabels=CLASS_LABELS, yticklabels=CLASS_LABELS
    )
    plt.ylabel('Actual')
    plt.xlabel('Predicted')
    plt.title(f'Confusion Matrix – Test AUC: {auc:.4f}')
    plt.tight_layout()


def save_confusion_matrix():
    """Save the current figure to confusion_matrix.png."""
    path = os.path.join(RESULTS_DIR, "confusion_matrix.png")
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"\nConfusion matrix saved -> {path}")


def report_confusion_matrix(y_test, probabilities, auc):
    """Draw and save the confusion matrix.

    Args:
        y_test: True classes of the test set.
        probabilities: Predicted probabilities of HomeNoLose.
        auc: Test AUC shown in the title.
    """
    draw_confusion_matrix(confusion_matrix(y_test, to_classes(probabilities)), auc)
    save_confusion_matrix()


# ---------------------------------------------------------------------------
# Full results in JSON
# ---------------------------------------------------------------------------
def build_results(metrics, training):
    """Combine the test metrics with the training results.

    Args:
        metrics: Test metrics.
        training: Training results of the base model.
    """
    return {
        "task": "HomeNoLose vs AwayWin",
        "model": "Base (25 features)",
        "cv_auc_mean": training["cv_auc_mean"],
        "cv_auc_std": training["cv_auc_std"],
        "test_accuracy": metrics["accuracy"],
        "test_f1": metrics["f1"],
        "test_auc": metrics["auc"],
        "test_logloss": metrics["logloss"],
        "training_time_sec": training["training_time_sec"],
        "best_params": training["best_params"],
        "final_validation_metrics": training["validation_metrics"],
    }


def save_results(metrics, training):
    """Save the full results to binary_results.json.

    Args:
        metrics: Map of metric names to values.
        training: Training results of the base model.
    """
    save_json(build_results(metrics, training), os.path.join(RESULTS_DIR, "binary_results.json"))
    print("Results updated -> results/binary_results.json")


# ---------------------------------------------------------------------------
# 20 sample matches from test data
# ---------------------------------------------------------------------------
def choose_sample(size):
    """Return random row positions; the same ones every time.

    Args:
        size: Number of rows to choose from.
    """
    np.random.seed(RANDOM_STATE)
    return np.random.choice(size, size=SAMPLE_SIZE, replace=False)


def class_names(classes):
    """Convert classes 1/0 to HomeNoLose/AwayWin.

    Args:
        classes: Classes 0/1.
    """
    return ['HomeNoLose' if value == 1 else 'AwayWin' for value in classes]


def verdicts(predicted, actual):
    """Return CORRECT or ERROR for each prediction.

    Args:
        predicted: Predicted class names.
        actual: True class names.
    """
    return ['CORRECT' if pred == real else 'ERROR' for pred, real in zip(predicted, actual)]


def add_predictions(sample, probabilities, y_true):
    """Add the prediction, the actual class and the verdict of each match.

    Args:
        sample: Sample matches with predictions.
        probabilities: Predicted probabilities of HomeNoLose.
        y_true: True classes.
    """
    sample['P(HomeNoLose)'] = probabilities.round(4)
    sample['Predicted'] = class_names(to_classes(probabilities))
    sample['Actual'] = class_names(y_true)
    sample['VERDICT'] = verdicts(sample['Predicted'], sample['Actual'])


def number_rows(sample):
    """Number the rows from 1.

    Args:
        sample: Sample matches with predictions.
    """
    sample.index += 1
    return sample.rename_axis('No.')


def build_sample(X_test, y_test, probabilities):
    """Return sample test matches with their predictions.

    Args:
        X_test: Feature matrix of the test set.
        y_test: True classes of the test set.
        probabilities: Predicted probabilities of HomeNoLose.
    """
    chosen = choose_sample(len(X_test))
    sample = pd.DataFrame(X_test[chosen], columns=FEATURE_COLS_BASE)
    add_predictions(sample, probabilities[chosen], y_test[chosen])
    return number_rows(sample)


def print_sample(sample):
    """Print the sample matches.

    Args:
        sample: Sample matches with predictions.
    """
    print("\n")
    print_header("20 SAMPLE MATCHES FROM TEST DATA", 40)
    print(sample.to_string(float_format="{:.2f}".format))


def save_sample(sample):
    """Save the sample matches to sample_matches_test.csv.

    Args:
        sample: Sample matches with predictions.
    """
    csv_path = os.path.join(RESULTS_DIR, "sample_matches_test.csv")
    sample.to_csv(csv_path, index=True, encoding='utf-8-sig')
    print(f"\nSample matches saved -> {csv_path}")


def report_sample(X_test, y_test, probabilities):
    """Print and save sample matches with their predictions.

    Args:
        X_test: Feature matrix of the test set.
        y_test: True classes of the test set.
        probabilities: Predicted probabilities of HomeNoLose.
    """
    sample = build_sample(X_test, y_test, probabilities)
    print_sample(sample)
    save_sample(sample)


def print_completion(metrics):
    """Print the final test metrics.

    Args:
        metrics: Map of metric names to values.
    """
    print()
    print_header("TESTING COMPLETE", 40)
    print(f"Test Accuracy: {metrics['accuracy']:.4f}")
    print(f"Test F1: {metrics['f1']:.4f}")
    print(f"Test AUC: {metrics['auc']:.4f}")
    print(f"Test LogLoss: {metrics['logloss']:.4f}")


def main():
    """Evaluate the base model on the test set."""
    os.makedirs(RESULTS_DIR, exist_ok=True)
    model = load_model()
    X_test, y_test = load_test_data()
    training = load_training_results()
    print(f"Best parameters: {training['best_params']}")

    probabilities = model.predict_proba(X_test)[:, 1]
    metrics = compute_metrics(y_test, probabilities)
    print_metrics(metrics)
    report_confusion_matrix(y_test, probabilities, metrics["auc"])
    save_results(metrics, training)
    report_sample(X_test, y_test, probabilities)
    print_completion(metrics)


if __name__ == "__main__":
    main()
