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
    CLASS_LABELS, FEATURE_COLUMNS_BASE, MODEL_COMPARISON_PATH, MODELS_DIR, RANDOM_STATE, RESULTS_DIR, SAMPLE_SIZE,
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
    train_features, test_features, train_target, test_target = split_off_test(load_features(), load_target())
    return test_features, test_target


def load_training_results():
    """Return the training results of the base model."""
    with open(MODEL_COMPARISON_PATH, "r") as file:
        return json.load(file)["comparison"][0]


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------
def compute_metrics(test_target, probabilities):
    """Return accuracy, F1, AUC and log loss.

    Args:
        test_target: True classes of the test set.
        probabilities: Predicted probabilities of HomeNoLose.
    """
    predictions = to_classes(probabilities)
    return {
        "accuracy": float(accuracy_score(test_target, predictions)),
        "f1": float(f1_score(test_target, predictions)),
        "auc": float(roc_auc_score(test_target, probabilities)),
        "logloss": float(log_loss(test_target, probabilities)),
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
def draw_confusion_matrix(class_counts, auc):
    """Draw the confusion matrix as a heatmap.

    Args:
        class_counts: Confusion matrix.
        auc: Test AUC shown in the title.
    """
    plt.figure(figsize=(7, 6))
    sns.heatmap(
        class_counts, annot=True, fmt='d', cmap='Blues',
        xticklabels=CLASS_LABELS, yticklabels=CLASS_LABELS
    )
    plt.ylabel('Actual')
    plt.xlabel('Predicted')
    plt.title(f'Confusion Matrix – Test AUC: {auc:.4f}')
    plt.tight_layout()


def save_confusion_matrix():
    """Save the current figure to confusion_matrix.png."""
    image_path = os.path.join(RESULTS_DIR, "confusion_matrix.png")
    plt.savefig(image_path, dpi=150)
    plt.close()
    print(f"\nConfusion matrix saved -> {image_path}")


def report_confusion_matrix(test_target, probabilities, auc):
    """Draw and save the confusion matrix.

    Args:
        test_target: True classes of the test set.
        probabilities: Predicted probabilities of HomeNoLose.
        auc: Test AUC shown in the title.
    """
    draw_confusion_matrix(confusion_matrix(test_target, to_classes(probabilities)), auc)
    save_confusion_matrix()


# ---------------------------------------------------------------------------
# Full results in JSON
# ---------------------------------------------------------------------------
def build_results(metrics, training_results):
    """Combine the test metrics with the training results.

    Args:
        metrics: Test metrics.
        training_results: Training results of the base model.
    """
    return {
        "task": "HomeNoLose vs AwayWin",
        "model": "Base (25 features)",
        "cv_auc_mean": training_results["cv_auc_mean"],
        "cv_auc_std": training_results["cv_auc_std"],
        "test_accuracy": metrics["accuracy"],
        "test_f1": metrics["f1"],
        "test_auc": metrics["auc"],
        "test_logloss": metrics["logloss"],
        "training_time_sec": training_results["training_time_sec"],
        "best_params": training_results["best_params"],
        "final_validation_metrics": training_results["validation_metrics"],
    }


def save_results(metrics, training_results):
    """Save the full results to binary_results.json.

    Args:
        metrics: Map of metric names to values.
        training_results: Training results of the base model.
    """
    save_json(build_results(metrics, training_results), os.path.join(RESULTS_DIR, "binary_results.json"))
    print("Results updated -> results/binary_results.json")


# ---------------------------------------------------------------------------
# 20 sample matches from test data
# ---------------------------------------------------------------------------
def choose_sample(row_count):
    """Return random row positions; the same ones every time.

    Args:
        row_count: Number of rows to choose from.
    """
    np.random.seed(RANDOM_STATE)
    return np.random.choice(row_count, size=SAMPLE_SIZE, replace=False)


def class_names(classes):
    """Convert classes 1/0 to HomeNoLose/AwayWin.

    Args:
        classes: Classes 0/1.
    """
    return ['HomeNoLose' if class_value == 1 else 'AwayWin' for class_value in classes]


def verdicts(predicted, actual):
    """Return CORRECT or ERROR for each prediction.

    Args:
        predicted: Predicted class names.
        actual: True class names.
    """
    return ['CORRECT' if predicted_class == actual_class else 'ERROR' for predicted_class, actual_class in zip(predicted, actual)]


def add_predictions(sample_matches, probabilities, true_classes):
    """Add the prediction, the actual class and the verdict of each match.

    Args:
        sample_matches: Sample matches with predictions.
        probabilities: Predicted probabilities of HomeNoLose.
        true_classes: True classes.
    """
    sample_matches['P(HomeNoLose)'] = probabilities.round(4)
    sample_matches['Predicted'] = class_names(to_classes(probabilities))
    sample_matches['Actual'] = class_names(true_classes)
    sample_matches['VERDICT'] = verdicts(sample_matches['Predicted'], sample_matches['Actual'])


def number_rows(sample_matches):
    """Number the rows from 1.

    Args:
        sample_matches: Sample matches with predictions.
    """
    sample_matches.index += 1
    return sample_matches.rename_axis('No.')


def build_sample(test_features, test_target, probabilities):
    """Return sample test matches with their predictions.

    Args:
        test_features: Feature matrix of the test set.
        test_target: True classes of the test set.
        probabilities: Predicted probabilities of HomeNoLose.
    """
    chosen_rows = choose_sample(len(test_features))
    sample_matches = pd.DataFrame(test_features[chosen_rows], columns=FEATURE_COLUMNS_BASE)
    add_predictions(sample_matches, probabilities[chosen_rows], test_target[chosen_rows])
    return number_rows(sample_matches)


def print_sample(sample_matches):
    """Print the sample matches.

    Args:
        sample_matches: Sample matches with predictions.
    """
    print("\n")
    print_header("20 SAMPLE MATCHES FROM TEST DATA", 40)
    print(sample_matches.to_string(float_format="{:.2f}".format))


def save_sample(sample_matches):
    """Save the sample matches to sample_matches_test.csv.

    Args:
        sample_matches: Sample matches with predictions.
    """
    csv_path = os.path.join(RESULTS_DIR, "sample_matches_test.csv")
    sample_matches.to_csv(csv_path, index=True, encoding='utf-8-sig')
    print(f"\nSample matches saved -> {csv_path}")


def report_sample(test_features, test_target, probabilities):
    """Print and save sample matches with their predictions.

    Args:
        test_features: Feature matrix of the test set.
        test_target: True classes of the test set.
        probabilities: Predicted probabilities of HomeNoLose.
    """
    sample_matches = build_sample(test_features, test_target, probabilities)
    print_sample(sample_matches)
    save_sample(sample_matches)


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
    test_features, test_target = load_test_data()
    training_results = load_training_results()
    print(f"Best parameters: {training_results['best_params']}")

    probabilities = model.predict_proba(test_features)[:, 1]
    metrics = compute_metrics(test_target, probabilities)
    print_metrics(metrics)
    report_confusion_matrix(test_target, probabilities, metrics["auc"])
    save_results(metrics, training_results)
    report_sample(test_features, test_target, probabilities)
    print_completion(metrics)


if __name__ == "__main__":
    main()
