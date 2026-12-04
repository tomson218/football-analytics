"""
train_models.py — Train 3 CatBoost models from scratch on raw data (no scaler).

1. **Base Model** — 25 features (all numerical features from matches_cleaned.csv)
2. **10-Feature Model** — 10 top features selected by importance from the base model.
3. **6-Feature Model** — 6 top features selected by importance from the base model.

Each model is trained with grid search + 5-fold CV.

CatBoost works with raw data — no feature scaling is needed.

Output:
  - models/catboost_base.cbm
  - models/catboost_10feat.cbm
  - models/catboost_6feat.cbm
  - results/model_comparison.json
  - results/model_comparison_table.csv
  - results/feature_importance_base.png
  - results/feature_importance_10feat.png
  - results/feature_importance_6feat.png
"""
import os
import time
from typing import NamedTuple
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score, log_loss
from dataset import load_features, load_target, split_off_test, split_off_validation, to_classes
from common.constants import (
    FEATURE_COLUMNS_10, FEATURE_COLUMNS_6, FEATURE_COLUMNS_BASE, MODEL_COMPARISON_PATH, MODELS_DIR,
    PARAM_GRID, RANDOM_STATE, RESULTS_DIR, VALIDATION_METRICS,
)
from reporting import print_header, save_json


class ModelConfig(NamedTuple):
    """What distinguishes one trained model from another."""
    feature_names: list
    display_name: str
    file_suffix: str


class Split(NamedTuple):
    """One part of the data."""
    features: np.ndarray
    target: np.ndarray


MODELS = [
    ModelConfig(FEATURE_COLUMNS_BASE, "Base (25 features)", "base"),
    ModelConfig(FEATURE_COLUMNS_10, "10-Feature (top 10)", "10feat"),
    ModelConfig(FEATURE_COLUMNS_6, "6-Feature (top 6)", "6feat"),
]

DIVIDER = f"  {'-'*40}"


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def load_splits():
    """Load the data and return it as {split name: Split}."""
    remaining_features, test_features, remaining_target, test_target = split_off_test(load_features(), load_target())
    train_features, validation_features, train_target, validation_target = split_off_validation(remaining_features, remaining_target)
    return {
        'train': Split(train_features, train_target),
        'validation': Split(validation_features, validation_target),
        'test': Split(test_features, test_target),
    }


def print_splits(splits):
    """Print the size of the data and of each split.

    Args:
        splits: Map of split names to the parts of the data.
    """
    print(f"Loaded data: {sum(len(split.target) for split in splits.values())} matches")
    print(f"Train: {splits['train'].features.shape}, Val: {splits['validation'].features.shape}, Test: {splits['test'].features.shape}")


def select_features(splits, feature_names):
    """Keep only the given feature columns in every split.

    Args:
        splits: Map of split names to the parts of the data.
        feature_names: Names of the features, in training order.
    """
    indices = [FEATURE_COLUMNS_BASE.index(feature_name) for feature_name in feature_names]
    return {name: Split(split.features[:, indices], split.target) for name, split in splits.items()}


# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------
def run_grid_search(train_pool):
    """Search for the best hyperparameters with 5-fold cross-validation.

    Args:
        train_pool: CatBoost pool with the training data.
    """
    print("  Grid search with 5-fold CV...")
    model = CatBoostClassifier(
        loss_function='Logloss',
        eval_metric='AUC',
        random_seed=RANDOM_STATE,
        thread_count=-1,
        verbose=False,
        early_stopping_rounds=100
    )
    return model.grid_search(PARAM_GRID, train_pool, cv=5, plot=False, verbose=0)


def best_cv_auc(cv_results):
    """Return the mean and standard deviation of the best cross-validated AUC.

    Args:
        cv_results: Cross-validation results of the grid search.
    """
    best_index = np.argmax(cv_results["test-AUC-mean"])
    return cv_results["test-AUC-mean"][best_index], cv_results["test-AUC-std"][best_index]


def build_final_model(hyperparameters):
    """Create a CatBoost classifier with the chosen hyperparameters.

    Args:
        hyperparameters: Hyperparameters.
    """
    return CatBoostClassifier(
        **hyperparameters,
        loss_function='Logloss',
        custom_metric=['AUC', 'Accuracy', 'Precision', 'Recall'],
        eval_metric='AUC',
        random_seed=RANDOM_STATE,
        thread_count=-1,
        verbose=False
    )


def fit_timed(model, train_pool, validation_pool):
    """Fit the model and return the training time in seconds.

    Args:
        model: Trained CatBoost model.
        train_pool: CatBoost pool with the training data.
        validation_pool: CatBoost pool with the validation data.
    """
    start_time = time.time()
    model.fit(train_pool, eval_set=validation_pool, plot=False)
    return time.time() - start_time


def save_model(model, suffix):
    """Save the model to models/catboost_<suffix>.cbm.

    Args:
        model: Trained CatBoost model.
        suffix: File name suffix of the model.
    """
    model_path = os.path.join(MODELS_DIR, f"catboost_{suffix}.cbm")
    model.save_model(model_path)
    print(f"  Model saved -> {model_path}")


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------
def validation_metrics(model):
    """Return the validation metrics after the last training iteration.

    Args:
        model: Trained CatBoost model.
    """
    metric_history = model.get_evals_result()['validation']
    return {metric_name: float(metric_history[metric_name][-1]) for metric_name in VALIDATION_METRICS}


def compute_test_metrics(model, test_features, test_target):
    """Return AUC, accuracy, F1 and log loss on the test set.

    Args:
        model: Trained CatBoost model.
        test_features: Feature matrix of the test set.
        test_target: True classes of the test set.
    """
    probabilities = model.predict_proba(test_features)[:, 1]
    predictions = to_classes(probabilities)
    return {
        "AUC": float(roc_auc_score(test_target, probabilities)),
        "Accuracy": float(accuracy_score(test_target, predictions)),
        "F1": float(f1_score(test_target, predictions)),
        "Logloss": float(log_loss(test_target, probabilities)),
    }


def feature_importance(model, feature_names):
    """Return the importance of each feature.

    Args:
        model: Trained CatBoost model.
        feature_names: Names of the features, in training order.
    """
    importance_values = model.get_feature_importance(type='PredictionValuesChange')
    return {feature_name: float(importance_value) for feature_name, importance_value in zip(feature_names, importance_values)}


def sorted_importance(importance_by_feature):
    """Return (feature, importance) pairs, most important first.

    Args:
        importance_by_feature: Map of feature names to importance.
    """
    return sorted(importance_by_feature.items(), key=lambda feature_and_importance: feature_and_importance[1], reverse=True)


def to_native(value):
    """Convert a NumPy scalar to a Python number, so it can be saved as JSON.

    Args:
        value: NumPy scalar or any other value.
    """
    return value.item() if isinstance(value, np.generic) else value


# ---------------------------------------------------------------------------
# Console output of one model
# ---------------------------------------------------------------------------
def print_model_header(model_name, feature_names):
    """Print which model is being trained and on which features.

    Args:
        model_name: Display name of the model.
        feature_names: Names of the features, in training order.
    """
    print()
    print_header(f"Training: {model_name} ({len(feature_names)} features)", 60)
    print(f"Features: {feature_names}")


def print_grid_result(cv_auc_mean, cv_auc_std, best_params):
    """Print the outcome of the grid search.

    Args:
        cv_auc_mean: Mean cross-validated AUC.
        cv_auc_std: Standard deviation of the cross-validated AUC.
        best_params: Best hyperparameters.
    """
    print(f"  CV AUC: {cv_auc_mean:.4f} +/- {cv_auc_std:.4f}")
    print(f"  Best params: {best_params}")


def print_metrics(title, metrics, labelled_metrics):
    """Print a titled list of metrics.

    Args:
        title: Title text.
        metrics: Map of metric names to values.
        labelled_metrics: (label, metric name) pairs to print.
    """
    print(f"  {title}:")
    for label, metric_name in labelled_metrics:
        print(f"    {label:<10}: {metrics[metric_name]:.4f}")
    print(DIVIDER)


def print_cumulative_importance(importance_by_feature):
    """Print the feature importance with a running total.

    Args:
        importance_by_feature: Map of feature names to importance.
    """
    print("  Feature Importance (sorted descending):")
    cumulative_importance = 0.0
    for feature, importance_value in sorted_importance(importance_by_feature):
        cumulative_importance += importance_value
        print(f"    {feature}: {importance_value:.2f}% (cumulative: {cumulative_importance:.2f}%)")


def print_model_report(model_result):
    """Print the metrics and feature importance of one model.

    Args:
        model_result: Training results of one model.
    """
    print(f"\n{DIVIDER}")
    print_metrics("Validation Metrics", model_result["validation_metrics"], [
        ("AUC", "AUC"), ("Accuracy", "Accuracy"), ("Precision", "Precision"),
        ("Recall", "Recall"), ("LogLoss", "Logloss"),
    ])
    print_metrics("Test Metrics", model_result["test_metrics"], [
        ("AUC", "AUC"), ("Accuracy", "Accuracy"), ("F1", "F1"), ("LogLoss", "Logloss"),
    ])
    print_cumulative_importance(model_result["feature_importance"])


# ---------------------------------------------------------------------------
# Training and evaluation of one model
# ---------------------------------------------------------------------------
def find_best_params(train_pool):
    """Return the grid search outcome: best parameters, CV AUC mean and std.

    Args:
        train_pool: CatBoost pool with the training data.
    """
    grid_result = run_grid_search(train_pool)
    cv_auc_mean, cv_auc_std = best_cv_auc(grid_result["cv_results"])
    print_grid_result(cv_auc_mean, cv_auc_std, grid_result["params"])
    return grid_result["params"], cv_auc_mean, cv_auc_std


def train_model(splits, config):
    """Train a CatBoost model with grid search, save it and return its results.

    Args:
        splits: Map of split names to the parts of the data.
        config: Features and names of the model.
    """
    print_model_header(config.display_name, config.feature_names)
    selected_splits = select_features(splits, config.feature_names)
    train_pool, validation_pool = Pool(*selected_splits['train']), Pool(*selected_splits['validation'])

    best_params, cv_auc_mean, cv_auc_std = find_best_params(train_pool)
    model = build_final_model(best_params)
    training_time = fit_timed(model, train_pool, validation_pool)
    save_model(model, config.file_suffix)

    return {
        "model_name": config.display_name,
        "features_count": len(config.feature_names),
        "features": config.feature_names,
        "best_params": {parameter_name: to_native(parameter_value) for parameter_name, parameter_value in best_params.items()},
        "cv_auc_mean": float(cv_auc_mean),
        "cv_auc_std": float(cv_auc_std),
        "training_time_sec": float(training_time),
        "validation_metrics": validation_metrics(model),
        "test_metrics": compute_test_metrics(model, *selected_splits['test']),
        "feature_importance": feature_importance(model, config.feature_names),
    }


def train_all(splits):
    """Train every model and return their results.

    Args:
        splits: Map of split names to the parts of the data.
    """
    return [train_model(splits, config) for config in MODELS]


# ---------------------------------------------------------------------------
# Comparison of all models
# ---------------------------------------------------------------------------
def build_comparison_row(model_result):
    """Return one row of the model comparison table.

    Args:
        model_result: Training results of one model.
    """
    validation_scores, test_scores = model_result["validation_metrics"], model_result["test_metrics"]
    return {
        "Model": model_result["model_name"],
        "Features": model_result["features_count"],
        "Feature List": ", ".join(model_result["features"]),
        "CV AUC": f"{model_result['cv_auc_mean']:.4f}",
        "CV AUC Std": f"{model_result['cv_auc_std']:.4f}",
        "Val AUC": f"{validation_scores['AUC']:.4f}",
        "Val Accuracy": f"{validation_scores['Accuracy']:.4f}",
        "Val Precision": f"{validation_scores['Precision']:.4f}",
        "Val Recall": f"{validation_scores['Recall']:.4f}",
        "Val LogLoss": f"{validation_scores['Logloss']:.4f}",
        "Test AUC": f"{test_scores['AUC']:.4f}",
        "Test Accuracy": f"{test_scores['Accuracy']:.4f}",
        "Test F1": f"{test_scores['F1']:.4f}",
        "Test LogLoss": f"{test_scores['Logloss']:.4f}",
        "Training Time (s)": f"{model_result['training_time_sec']:.2f}",
    }


def print_comparison_table(table):
    """Print the model comparison table.

    Args:
        table: Model comparison table.
    """
    print("\n")
    print_header("MODEL COMPARISON TABLE", 80)
    print(table.to_string(index=False))


def save_comparison_table(table):
    """Save the comparison table to model_comparison_table.csv.

    Args:
        table: Model comparison table.
    """
    csv_path = os.path.join(RESULTS_DIR, "model_comparison_table.csv")
    table.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"\nComparison table saved -> {csv_path}")


def summarize(model_result, field_names):
    """Return the given fields of a result followed by its main test metrics.

    Args:
        model_result: Training results of one model.
        field_names: Names of the result fields to keep.
    """
    test_scores = model_result["test_metrics"]
    return {
        **{field_name: model_result[field_name] for field_name in field_names},
        "test_auc": test_scores["AUC"], "test_accuracy": test_scores["Accuracy"], "test_f1": test_scores["F1"],
    }


def build_full_results(training_results):
    """Return the results of all models with a short summary.

    Args:
        training_results: Training results of all models.
    """
    base_model, ten_feature_model, six_feature_model = training_results
    return {
        "comparison": training_results,
        "summary": {
            "base_model": summarize(base_model, ["features_count"]),
            "ten_feature_model": summarize(ten_feature_model, ["features_count", "features"]),
            "six_feature_model": summarize(six_feature_model, ["features_count", "features"]),
        }
    }


def save_full_results(training_results):
    """Save the results of all models to model_comparison.json.

    Args:
        training_results: Training results of all models.
    """
    save_json(build_full_results(training_results), MODEL_COMPARISON_PATH)
    print(f"\nFull results saved -> {MODEL_COMPARISON_PATH}")


# ---------------------------------------------------------------------------
# Feature importance charts
# ---------------------------------------------------------------------------
def draw_importance_bars(panel, importance_by_feature):
    """Draw a horizontal bar for each feature.

    Args:
        panel: Matplotlib axes to draw on.
        importance_by_feature: Map of feature names to importance.
    """
    features, importance_values = zip(*sorted_importance(importance_by_feature))
    bar_positions = range(len(features))
    panel.barh(bar_positions, importance_values, color=plt.cm.viridis(np.linspace(0.2, 0.8, len(features))))
    panel.set_yticks(bar_positions)
    panel.set_yticklabels(features, fontsize=10)


def label_importance_chart(panel, model_result):
    """Add the title and axis label to an importance chart.

    Args:
        panel: Matplotlib axes to draw on.
        model_result: Training results of one model.
    """
    panel.set_xlabel("Importance (%)")
    panel.set_title(f"{model_result['model_name']}\nTest AUC: {model_result['test_metrics']['AUC']:.4f}")
    panel.invert_yaxis()


def save_importance_chart(suffix):
    """Save the current figure to feature_importance_<suffix>.png.

    Args:
        suffix: File name suffix of the model.
    """
    plot_path = os.path.join(RESULTS_DIR, f"feature_importance_{suffix}.png")
    plt.tight_layout()
    plt.savefig(plot_path, dpi=150)
    plt.close()
    print(f"Feature importance chart saved -> {plot_path}")


def plot_importance(model_result, suffix):
    """Draw and save the feature importance chart of one model.

    Args:
        model_result: Training results of one model.
        suffix: File name suffix of the model.
    """
    panel = plt.figure(figsize=(10, max(4, model_result["features_count"] * 0.5))).add_subplot()
    draw_importance_bars(panel, model_result["feature_importance"])
    label_importance_chart(panel, model_result)
    save_importance_chart(suffix)


def plot_all_importance(training_results):
    """Draw and save the feature importance charts of all models.

    Args:
        training_results: Training results of all models.
    """
    for model_result, config in zip(training_results, MODELS):
        plot_importance(model_result, config.file_suffix)


def report_models(training_results):
    """Print the report of every model.

    Args:
        training_results: Training results of all models.
    """
    for model_result in training_results:
        print(f"\n{model_result['model_name']}:")
        print_model_report(model_result)


def create_output_folders():
    """Create the folders for models and results."""
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)


def report_comparison(training_results):
    """Print and save the model comparison table.

    Args:
        training_results: Training results of all models.
    """
    table = pd.DataFrame([build_comparison_row(model_result) for model_result in training_results])
    print_comparison_table(table)
    save_comparison_table(table)


def main():
    """Train, compare and save all models."""
    create_output_folders()
    splits = load_splits()
    print_splits(splits)
    training_results = train_all(splits)
    report_models(training_results)
    report_comparison(training_results)
    save_full_results(training_results)
    plot_all_importance(training_results)


if __name__ == "__main__":
    main()
