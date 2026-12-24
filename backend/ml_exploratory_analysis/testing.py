"""
testing.py — Evaluate the base CatBoost model (25 features) on the test set.

Calculates Accuracy, F1, ROC AUC and LogLoss, compares them with two baselines
(always the same probability, and the bookmaker odds alone), draws the confusion matrix
and shows 20 random test matches with their predictions.

Export:
  - results/sample_matches_test.csv — 20 matches with predictions
  - results/confusion_matrix.png — confusion matrix
  - results/binary_results.json — test results, baselines and results from training
"""
import json
import os
import matplotlib
matplotlib.use('Agg')  # no GUI, only save to file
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


def compute_metrics(y_true, probabilities):
    """Return accuracy, F1, AUC and log loss for the test set."""
    predictions = to_classes(probabilities)
    return {
        "accuracy": float(accuracy_score(y_true, predictions)),
        "f1": float(f1_score(y_true, predictions)),
        "auc": float(roc_auc_score(y_true, probabilities)),
        "logloss": float(log_loss(y_true, probabilities)),
    }


def bookmaker_probabilities(X):
    """P(HomeNoLose) from the average 1X2 odds, without the bookmaker margin."""
    columns = [FEATURE_COLUMNS_BASE.index(name) for name in ('OddHome', 'OddDraw', 'OddAway')]
    implied = 1 / X[:, columns]
    return 1 - implied[:, 2] / implied.sum(axis=1)


def compute_baselines(X_test, y_train, y_test):
    """Test metrics of predictions made without a model; a useful model has to beat both."""
    home_no_lose_share = np.full(len(y_test), y_train.mean())
    return {
        "constant": compute_metrics(y_test, home_no_lose_share),
        "bookmaker": compute_metrics(y_test, bookmaker_probabilities(X_test)),
    }


def save_confusion_matrix(y_true, probabilities, auc):
    """Draw the confusion matrix as a heatmap and save it to results/."""
    matrix = confusion_matrix(y_true, to_classes(probabilities))

    plt.figure(figsize=(7, 6))
    sns.heatmap(matrix, annot=True, fmt='d', cmap='Blues', xticklabels=CLASS_LABELS, yticklabels=CLASS_LABELS)
    plt.ylabel('Actual')
    plt.xlabel('Predicted')
    plt.title(f'Confusion Matrix – Test AUC: {auc:.4f}')
    plt.tight_layout()

    image_path = os.path.join(RESULTS_DIR, "confusion_matrix.png")
    plt.savefig(image_path, dpi=150)
    plt.close()
    print(f"\nConfusion matrix saved -> {image_path}")


def save_results(metrics, baselines, training_results):
    """Save the test metrics, the baselines and the training results to binary_results.json."""
    results = {
        "task": "HomeNoLose vs AwayWin",
        "model": "Base (25 features)",
        "cv_auc_mean": training_results["cv_auc_mean"],
        "cv_auc_std": training_results["cv_auc_std"],
        "test_accuracy": metrics["accuracy"],
        "test_f1": metrics["f1"],
        "test_auc": metrics["auc"],
        "test_logloss": metrics["logloss"],
        "baselines": baselines,
        "training_time_sec": training_results["training_time_sec"],
        "best_params": training_results["best_params"],
        "final_validation_metrics": training_results["validation_metrics"],
    }
    with open(os.path.join(RESULTS_DIR, "binary_results.json"), "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, ensure_ascii=False)
    print("Results updated -> results/binary_results.json")


def choose_sample(row_count):
    """Pick SAMPLE_SIZE random rows, always the same ones (fixed seed)."""
    np.random.seed(RANDOM_STATE)
    return np.random.choice(row_count, size=SAMPLE_SIZE, replace=False)


def class_names(classes):
    """1 -> HomeNoLose, 0 -> AwayWin."""
    return ['HomeNoLose' if c == 1 else 'AwayWin' for c in classes]


def build_sample(X_test, y_test, probabilities):
    """Return a table with 20 random test matches and what the model predicted for them."""
    rows = choose_sample(len(X_test))
    sample = pd.DataFrame(X_test[rows], columns=FEATURE_COLUMNS_BASE)

    sample['P(HomeNoLose)'] = probabilities[rows].round(4)
    sample['Predicted'] = class_names(to_classes(probabilities[rows]))
    sample['Actual'] = class_names(y_test[rows])
    sample['VERDICT'] = ['CORRECT' if p == a else 'ERROR' for p, a in zip(sample['Predicted'], sample['Actual'])]

    # number the rows from 1 instead of 0
    sample.index += 1
    return sample.rename_axis('No.')


def main():
    os.makedirs(RESULTS_DIR, exist_ok=True)

    model = CatBoostClassifier()
    model_path = os.path.join(MODELS_DIR, "catboost_base.cbm")
    model.load_model(model_path)
    print(f"Model loaded from {model_path}")

    # same split as in train_models.py
    X_train, X_test, y_train, y_test = split_off_test(load_features(), load_target())

    with open(MODEL_COMPARISON_PATH, "r") as file:
        training_results = json.load(file)["comparison"][0]  # base model is the first one
    print(f"Best parameters: {training_results['best_params']}")

    probabilities = model.predict_proba(X_test)[:, 1]
    metrics = compute_metrics(y_test, probabilities)
    baselines = compute_baselines(X_test, y_train, y_test)

    print("\n" + "=" * 40)
    print("TESTING RESULTS")
    print("=" * 40)
    print(f"Accuracy : {metrics['accuracy']:.4f}")
    print(f"F1-score : {metrics['f1']:.4f}")
    print(f"ROC AUC  : {metrics['auc']:.4f}")
    print(f"LogLoss  : {metrics['logloss']:.4f}")
    print("\nBaselines:")
    print(pd.DataFrame(baselines).T.to_string(float_format="{:.4f}".format))

    save_confusion_matrix(y_test, probabilities, metrics["auc"])
    save_results(metrics, baselines, training_results)

    sample = build_sample(X_test, y_test, probabilities)
    print("\n" + "=" * 40)
    print("20 SAMPLE MATCHES FROM TEST DATA")
    print("=" * 40)
    print(sample.to_string(float_format="{:.2f}".format))
    csv_path = os.path.join(RESULTS_DIR, "sample_matches_test.csv")
    sample.to_csv(csv_path, index=True, encoding='utf-8-sig')
    print(f"\nSample matches saved -> {csv_path}")


if __name__ == "__main__":
    main()
