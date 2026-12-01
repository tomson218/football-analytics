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
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score, log_loss
from dataset import load_features, load_target, split_off_test, split_off_validation, to_classes
from common.constants import (
    FEATURE_COLS_10, FEATURE_COLS_6, FEATURE_COLS_BASE, MODEL_COMPARISON_PATH, MODELS_DIR,
    PARAM_GRID, RANDOM_STATE, RESULTS_DIR, VALIDATION_METRICS,
)
from reporting import print_header, save_json

# Feature columns, display name and file suffix of each model
MODELS = [
    (FEATURE_COLS_BASE, "Base (25 features)", "base"),
    (FEATURE_COLS_10, "10-Feature (top 10)", "10feat"),
    (FEATURE_COLS_6, "6-Feature (top 6)", "6feat"),
]

DIVIDER = f"  {'-'*40}"


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def load_splits():
    """Load the data and return it as {split name: (X, y)}."""
    X_rest, X_test, y_rest, y_test = split_off_test(load_features(), load_target())
    X_train, X_val, y_train, y_val = split_off_validation(X_rest, y_rest)
    return {'train': (X_train, y_train), 'val': (X_val, y_val), 'test': (X_test, y_test)}


def print_splits(splits):
    """Print the size of the data and of each split.

    Args:
        splits: Map of split names to (X, y).
    """
    print(f"Loaded data: {sum(len(X) for X, _ in splits.values())} matches")
    print(f"Train: {splits['train'][0].shape}, Val: {splits['val'][0].shape}, Test: {splits['test'][0].shape}")


def select_features(splits, feature_names):
    """Keep only the given feature columns in every split.

    Args:
        splits: Map of split names to (X, y).
        feature_names: Names of the features, in training order.
    """
    indices = [FEATURE_COLS_BASE.index(name) for name in feature_names]
    return {split: (X[:, indices], y) for split, (X, y) in splits.items()}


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
    best = np.argmax(cv_results["test-AUC-mean"])
    return cv_results["test-AUC-mean"][best], cv_results["test-AUC-std"][best]


def build_final_model(params):
    """Create a CatBoost classifier with the chosen hyperparameters.

    Args:
        params: Hyperparameters.
    """
    return CatBoostClassifier(
        **params,
        loss_function='Logloss',
        custom_metric=['AUC', 'Accuracy', 'Precision', 'Recall'],
        eval_metric='AUC',
        random_seed=RANDOM_STATE,
        thread_count=-1,
        verbose=False
    )


def fit_timed(model, train_pool, val_pool):
    """Fit the model and return the training time in seconds.

    Args:
        model: Trained CatBoost model.
        train_pool: CatBoost pool with the training data.
        val_pool: CatBoost pool with the validation data.
    """
    start_time = time.time()
    model.fit(train_pool, eval_set=val_pool, plot=False)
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
    history = model.get_evals_result()['validation']
    return {name: float(history[name][-1]) for name in VALIDATION_METRICS}


def compute_test_metrics(model, X_test, y_test):
    """Return AUC, accuracy, F1 and log loss on the test set.

    Args:
        model: Trained CatBoost model.
        X_test: Feature matrix of the test set.
        y_test: True classes of the test set.
    """
    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = to_classes(probabilities)
    return {
        "AUC": float(roc_auc_score(y_test, probabilities)),
        "Accuracy": float(accuracy_score(y_test, predictions)),
        "F1": float(f1_score(y_test, predictions)),
        "Logloss": float(log_loss(y_test, probabilities)),
    }


def feature_importance(model, feature_names):
    """Return the importance of each feature.

    Args:
        model: Trained CatBoost model.
        feature_names: Names of the features, in training order.
    """
    importance = model.get_feature_importance(type='PredictionValuesChange')
    return {name: float(value) for name, value in zip(feature_names, importance)}


def sorted_importance(importance):
    """Return (feature, importance) pairs, most important first.

    Args:
        importance: Map of feature names to importance.
    """
    return sorted(importance.items(), key=lambda item: item[1], reverse=True)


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


def print_metrics(title, metrics, names):
    """Print a titled list of metrics.

    Args:
        title: Title text.
        metrics: Map of metric names to values.
        names: (label, metric name) pairs to print.
    """
    print(f"  {title}:")
    for label, name in names:
        print(f"    {label:<10}: {metrics[name]:.4f}")
    print(DIVIDER)


def print_cumulative_importance(importance):
    """Print the feature importance with a running total.

    Args:
        importance: Map of feature names to importance.
    """
    print("  Feature Importance (sorted descending):")
    cumulative = 0.0
    for feature, value in sorted_importance(importance):
        cumulative += value
        print(f"    {feature}: {value:.2f}% (cumulative: {cumulative:.2f}%)")


def print_model_report(result):
    """Print the metrics and feature importance of one model.

    Args:
        result: Training results of one model.
    """
    print(f"\n{DIVIDER}")
    print_metrics("Validation Metrics", result["validation_metrics"], [
        ("AUC", "AUC"), ("Accuracy", "Accuracy"), ("Precision", "Precision"),
        ("Recall", "Recall"), ("LogLoss", "Logloss"),
    ])
    print_metrics("Test Metrics", result["test_metrics"], [
        ("AUC", "AUC"), ("Accuracy", "Accuracy"), ("F1", "F1"), ("LogLoss", "Logloss"),
    ])
    print_cumulative_importance(result["feature_importance"])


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


def train_model(splits, feature_names, model_name, suffix):
    """Train a CatBoost model with grid search, save it and return its results.

    Args:
        splits: Map of split names to (X, y).
        feature_names: Names of the features, in training order.
        model_name: Display name of the model.
        suffix: File name suffix of the model.
    """
    print_model_header(model_name, feature_names)
    selected = select_features(splits, feature_names)
    train_pool, val_pool = Pool(*selected['train']), Pool(*selected['val'])

    best_params, cv_auc_mean, cv_auc_std = find_best_params(train_pool)
    model = build_final_model(best_params)
    training_time = fit_timed(model, train_pool, val_pool)
    save_model(model, suffix)

    return {
        "model_name": model_name,
        "features_count": len(feature_names),
        "features": feature_names,
        "best_params": {name: to_native(value) for name, value in best_params.items()},
        "cv_auc_mean": float(cv_auc_mean),
        "cv_auc_std": float(cv_auc_std),
        "training_time_sec": float(training_time),
        "validation_metrics": validation_metrics(model),
        "test_metrics": compute_test_metrics(model, *selected['test']),
        "feature_importance": feature_importance(model, feature_names),
    }


def train_all(splits):
    """Train every model and return their results.

    Args:
        splits: Map of split names to (X, y).
    """
    return [train_model(splits, *model) for model in MODELS]


# ---------------------------------------------------------------------------
# Comparison of all models
# ---------------------------------------------------------------------------
def build_comparison_row(result):
    """Return one row of the model comparison table.

    Args:
        result: Training results of one model.
    """
    validation, test = result["validation_metrics"], result["test_metrics"]
    return {
        "Model": result["model_name"],
        "Features": result["features_count"],
        "Feature List": ", ".join(result["features"]),
        "CV AUC": f"{result['cv_auc_mean']:.4f}",
        "CV AUC Std": f"{result['cv_auc_std']:.4f}",
        "Val AUC": f"{validation['AUC']:.4f}",
        "Val Accuracy": f"{validation['Accuracy']:.4f}",
        "Val Precision": f"{validation['Precision']:.4f}",
        "Val Recall": f"{validation['Recall']:.4f}",
        "Val LogLoss": f"{validation['Logloss']:.4f}",
        "Test AUC": f"{test['AUC']:.4f}",
        "Test Accuracy": f"{test['Accuracy']:.4f}",
        "Test F1": f"{test['F1']:.4f}",
        "Test LogLoss": f"{test['Logloss']:.4f}",
        "Training Time (s)": f"{result['training_time_sec']:.2f}",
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


def summarize(result, names):
    """Return the given fields of a result followed by its main test metrics.

    Args:
        result: Training results of one model.
        names: Names of the result fields to keep.
    """
    test = result["test_metrics"]
    return {
        **{name: result[name] for name in names},
        "test_auc": test["AUC"], "test_accuracy": test["Accuracy"], "test_f1": test["F1"],
    }


def build_full_results(results):
    """Return the results of all models with a short summary.

    Args:
        results: Training results of all models.
    """
    base, ten, six = results
    return {
        "comparison": results,
        "summary": {
            "base_model": summarize(base, ["features_count"]),
            "ten_feature_model": summarize(ten, ["features_count", "features"]),
            "six_feature_model": summarize(six, ["features_count", "features"]),
        }
    }


def save_full_results(results):
    """Save the results of all models to model_comparison.json.

    Args:
        results: Training results of all models.
    """
    save_json(build_full_results(results), MODEL_COMPARISON_PATH)
    print(f"\nFull results saved -> {MODEL_COMPARISON_PATH}")


# ---------------------------------------------------------------------------
# Feature importance charts
# ---------------------------------------------------------------------------
def draw_importance_bars(ax, importance):
    """Draw a horizontal bar for each feature.

    Args:
        ax: Matplotlib axes to draw on.
        importance: Map of feature names to importance.
    """
    features, values = zip(*sorted_importance(importance))
    positions = range(len(features))
    ax.barh(positions, values, color=plt.cm.viridis(np.linspace(0.2, 0.8, len(features))))
    ax.set_yticks(positions)
    ax.set_yticklabels(features, fontsize=10)


def label_importance_chart(ax, result):
    """Add the title and axis label to an importance chart.

    Args:
        ax: Matplotlib axes to draw on.
        result: Training results of one model.
    """
    ax.set_xlabel("Importance (%)")
    ax.set_title(f"{result['model_name']}\nTest AUC: {result['test_metrics']['AUC']:.4f}")
    ax.invert_yaxis()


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


def plot_importance(result, suffix):
    """Draw and save the feature importance chart of one model.

    Args:
        result: Training results of one model.
        suffix: File name suffix of the model.
    """
    _, ax = plt.subplots(figsize=(10, max(4, result["features_count"] * 0.5)))
    draw_importance_bars(ax, result["feature_importance"])
    label_importance_chart(ax, result)
    save_importance_chart(suffix)


def plot_all_importance(results):
    """Draw and save the feature importance charts of all models.

    Args:
        results: Training results of all models.
    """
    for result, (_, _, suffix) in zip(results, MODELS):
        plot_importance(result, suffix)


def report_models(results):
    """Print the report of every model.

    Args:
        results: Training results of all models.
    """
    for result in results:
        print(f"\n{result['model_name']}:")
        print_model_report(result)


def create_output_folders():
    """Create the folders for models and results."""
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)


def report_comparison(results):
    """Print and save the model comparison table.

    Args:
        results: Training results of all models.
    """
    table = pd.DataFrame([build_comparison_row(result) for result in results])
    print_comparison_table(table)
    save_comparison_table(table)


def main():
    """Train, compare and save all models."""
    create_output_folders()
    splits = load_splits()
    print_splits(splits)
    results = train_all(splits)
    report_models(results)
    report_comparison(results)
    save_full_results(results)
    plot_all_importance(results)


if __name__ == "__main__":
    main()
