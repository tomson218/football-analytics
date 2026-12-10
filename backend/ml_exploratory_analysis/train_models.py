"""
train_models.py — Train 3 CatBoost models on the raw data (no scaler).

1. Base model — all 25 numerical features from matches_cleaned.csv
2. 10-feature model — the 10 most important features of the base model
3. 6-feature model — the 6 most important features of the base model

Each model is tuned with grid search + 5-fold CV.

Output:
  - models/catboost_base.cbm, models/catboost_10feat.cbm, models/catboost_6feat.cbm
  - results/model_comparison.json
  - results/model_comparison_table.csv
  - results/feature_importance_base.png, _10feat.png, _6feat.png
"""
import json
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
    FEATURE_COLUMNS_10, FEATURE_COLUMNS_6, FEATURE_COLUMNS_BASE, MODEL_COMPARISON_PATH, MODELS_DIR,
    PARAM_GRID, RANDOM_STATE, RESULTS_DIR, VALIDATION_METRICS,
)

# (features, name shown in the results, suffix of the model file)
MODELS = [
    (FEATURE_COLUMNS_BASE, "Base (25 features)", "base"),
    (FEATURE_COLUMNS_10, "10-Feature (top 10)", "10feat"),
    (FEATURE_COLUMNS_6, "6-Feature (top 6)", "6feat"),
]


def select_features(X, feature_names):
    """Keep only the given columns of X (X has the columns of FEATURE_COLUMNS_BASE)."""
    indices = [FEATURE_COLUMNS_BASE.index(name) for name in feature_names]
    return X[:, indices]


def best_cv_auc(cv_results):
    """Return the mean and std of the best CV AUC from the grid search."""
    best = np.argmax(cv_results["test-AUC-mean"])
    return cv_results["test-AUC-mean"][best], cv_results["test-AUC-std"][best]


def to_native(value):
    """Convert numpy numbers to normal Python numbers (json can't save numpy types)."""
    if isinstance(value, np.generic):
        return value.item()
    return value


def compute_test_metrics(model, X_test, y_test):
    """Return AUC, accuracy, F1 and log loss on the test set."""
    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = to_classes(probabilities)
    return {
        "AUC": float(roc_auc_score(y_test, probabilities)),
        "Accuracy": float(accuracy_score(y_test, predictions)),
        "F1": float(f1_score(y_test, predictions)),
        "Logloss": float(log_loss(y_test, probabilities)),
    }


def train_model(data, feature_names, model_name, suffix):
    """Grid search + final training of one model. Saves the model and returns its results."""
    print("\n" + "=" * 60)
    print(f"Training: {model_name} ({len(feature_names)} features)")
    print("=" * 60)
    print(f"Features: {feature_names}")

    X_train = select_features(data['X_train'], feature_names)
    X_val = select_features(data['X_val'], feature_names)
    X_test = select_features(data['X_test'], feature_names)
    train_pool = Pool(X_train, data['y_train'])
    val_pool = Pool(X_val, data['y_val'])

    # 1. grid search with 5-fold CV
    print("  Grid search with 5-fold CV...")
    search_model = CatBoostClassifier(
        loss_function='Logloss',
        eval_metric='AUC',
        random_seed=RANDOM_STATE,
        thread_count=-1,
        verbose=False,
        early_stopping_rounds=100,
    )
    grid_result = search_model.grid_search(PARAM_GRID, train_pool, cv=5, plot=False, verbose=0)
    best_params = grid_result["params"]
    cv_auc_mean, cv_auc_std = best_cv_auc(grid_result["cv_results"])
    print(f"  CV AUC: {cv_auc_mean:.4f} +/- {cv_auc_std:.4f}")
    print(f"  Best params: {best_params}")

    # 2. train the final model with the best parameters
    model = CatBoostClassifier(
        **best_params,
        loss_function='Logloss',
        custom_metric=['AUC', 'Accuracy', 'Precision', 'Recall'],
        eval_metric='AUC',
        random_seed=RANDOM_STATE,
        thread_count=-1,
        verbose=False,
    )
    start = time.time()
    model.fit(train_pool, eval_set=val_pool, plot=False)
    training_time = time.time() - start

    model_path = os.path.join(MODELS_DIR, f"catboost_{suffix}.cbm")
    model.save_model(model_path)
    print(f"  Model saved -> {model_path}")

    # 3. collect the results
    val_history = model.get_evals_result()['validation']
    importance = model.get_feature_importance(type='PredictionValuesChange')

    return {
        "model_name": model_name,
        "features_count": len(feature_names),
        "features": feature_names,
        "best_params": {name: to_native(value) for name, value in best_params.items()},
        "cv_auc_mean": float(cv_auc_mean),
        "cv_auc_std": float(cv_auc_std),
        "training_time_sec": float(training_time),
        "validation_metrics": {metric: float(val_history[metric][-1]) for metric in VALIDATION_METRICS},
        "test_metrics": compute_test_metrics(model, X_test, data['y_test']),
        "feature_importance": {name: float(value) for name, value in zip(feature_names, importance)},
    }


def sorted_importance(importance):
    """Return (feature, importance) pairs, the most important first."""
    return sorted(importance.items(), key=lambda item: item[1], reverse=True)


def print_model_report(result):
    """Print validation metrics, test metrics and feature importance of one model."""
    val = result["validation_metrics"]
    test = result["test_metrics"]

    print(f"\n{result['model_name']}:")
    print("  Validation Metrics:")
    for metric in ["AUC", "Accuracy", "Precision", "Recall", "Logloss"]:
        print(f"    {metric:<10}: {val[metric]:.4f}")
    print("  Test Metrics:")
    for metric in ["AUC", "Accuracy", "F1", "Logloss"]:
        print(f"    {metric:<10}: {test[metric]:.4f}")

    print("  Feature Importance (sorted descending):")
    total = 0.0
    for feature, value in sorted_importance(result["feature_importance"]):
        total += value
        print(f"    {feature}: {value:.2f}% (cumulative: {total:.2f}%)")


def build_comparison_row(result):
    """One row of the comparison table (numbers formatted as text)."""
    val = result["validation_metrics"]
    test = result["test_metrics"]
    return {
        "Model": result["model_name"],
        "Features": result["features_count"],
        "Feature List": ", ".join(result["features"]),
        "CV AUC": f"{result['cv_auc_mean']:.4f}",
        "CV AUC Std": f"{result['cv_auc_std']:.4f}",
        "Val AUC": f"{val['AUC']:.4f}",
        "Val Accuracy": f"{val['Accuracy']:.4f}",
        "Val Precision": f"{val['Precision']:.4f}",
        "Val Recall": f"{val['Recall']:.4f}",
        "Val LogLoss": f"{val['Logloss']:.4f}",
        "Test AUC": f"{test['AUC']:.4f}",
        "Test Accuracy": f"{test['Accuracy']:.4f}",
        "Test F1": f"{test['F1']:.4f}",
        "Test LogLoss": f"{test['Logloss']:.4f}",
        "Training Time (s)": f"{result['training_time_sec']:.2f}",
    }


def build_full_results(results):
    """All results + a short summary of each model (this is what the API reads)."""
    base, ten, six = results

    def short(result):
        return {
            "features_count": result["features_count"],
            "test_auc": result["test_metrics"]["AUC"],
            "test_accuracy": result["test_metrics"]["Accuracy"],
            "test_f1": result["test_metrics"]["F1"],
        }

    return {
        "comparison": results,
        "summary": {
            "base_model": short(base),
            "ten_feature_model": {**short(ten), "features": ten["features"]},
            "six_feature_model": {**short(six), "features": six["features"]},
        },
    }


def plot_importance(result, suffix):
    """Draw a bar chart of the feature importance and save it to results/."""
    features, values = zip(*sorted_importance(result["feature_importance"]))
    positions = range(len(features))

    plt.figure(figsize=(10, max(4, result["features_count"] * 0.5)))
    plt.barh(positions, values, color=plt.cm.viridis(np.linspace(0.2, 0.8, len(features))))
    plt.yticks(positions, features, fontsize=10)
    plt.xlabel("Importance (%)")
    plt.title(f"{result['model_name']}\nTest AUC: {result['test_metrics']['AUC']:.4f}")
    plt.gca().invert_yaxis()
    plt.tight_layout()

    plot_path = os.path.join(RESULTS_DIR, f"feature_importance_{suffix}.png")
    plt.savefig(plot_path, dpi=150)
    plt.close()
    print(f"Feature importance chart saved -> {plot_path}")


def main():
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)

    # 80% train, 10% validation, 10% test
    X_rest, X_test, y_rest, y_test = split_off_test(load_features(), load_target())
    X_train, X_val, y_train, y_val = split_off_validation(X_rest, y_rest)
    data = {
        'X_train': X_train, 'y_train': y_train,
        'X_val': X_val, 'y_val': y_val,
        'X_test': X_test, 'y_test': y_test,
    }
    print(f"Loaded data: {len(y_train) + len(y_val) + len(y_test)} matches")
    print(f"Train: {X_train.shape}, Val: {X_val.shape}, Test: {X_test.shape}")

    results = []
    for feature_names, model_name, suffix in MODELS:
        results.append(train_model(data, feature_names, model_name, suffix))

    for result in results:
        print_model_report(result)

    table = pd.DataFrame([build_comparison_row(result) for result in results])
    print("\n" + "=" * 80)
    print("MODEL COMPARISON TABLE")
    print("=" * 80)
    print(table.to_string(index=False))
    csv_path = os.path.join(RESULTS_DIR, "model_comparison_table.csv")
    table.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f"\nComparison table saved -> {csv_path}")

    with open(MODEL_COMPARISON_PATH, "w", encoding="utf-8") as file:
        json.dump(build_full_results(results), file, indent=2, ensure_ascii=False)
    print(f"\nFull results saved -> {MODEL_COMPARISON_PATH}")

    for result, (feature_names, model_name, suffix) in zip(results, MODELS):
        plot_importance(result, suffix)


if __name__ == "__main__":
    main()
