"""
prediction/model_metrics.py — Return model metrics from model_comparison.json.
Returns metrics for the 6-feature model used in production,
plus comparison data for all 3 models (Base, 10-Feature, 6-Feature).
"""
import json
from typing import Dict, Any
from common.constants import MODEL_COMPARISON_PATH


def _load_results() -> Dict[str, Any]:
    """Read the training results from model_comparison.json."""
    with open(MODEL_COMPARISON_PATH, "r") as file:
        return json.load(file)


def _rounded(metrics: Dict[str, float]) -> Dict[str, float]:
    """Round every metric to 4 decimals.

    Args:
        metrics: Map of metric names to values.
    """
    return {metric_name: round(metric_value, 4) for metric_name, metric_value in metrics.items()}


def _sorted_importance(importance_by_feature: Dict[str, float]) -> Dict[str, float]:
    """Sort the features from the most to the least important, rounded to 2 decimals.

    Args:
        importance_by_feature: Map of feature names to importance.
    """
    sorted_features = sorted(importance_by_feature.items(), key=lambda item: item[1], reverse=True)
    return {feature_name: round(importance_value, 2) for feature_name, importance_value in sorted_features}


def _model_details(model_result: Dict[str, Any]) -> Dict[str, Any]:
    """Select and round the fields of one model for the API response.

    Args:
        model_result: Training results of one model.
    """
    return {
        "model_name": model_result["model_name"],
        "features_count": model_result["features_count"],
        "features": model_result["features"],
        "validation_metrics": _rounded(model_result["validation_metrics"]),
        "test_metrics": _rounded(model_result["test_metrics"]),
        "feature_importance": _sorted_importance(model_result["feature_importance"]),
    }


def get_model_metrics() -> Dict[str, Any]:
    """
    Load and return key model metrics from model_comparison.json.
    Returns a simplified dict with test AUC, accuracy, F1 for the 6-feature model.
    """
    six_feature_model = _load_results()["summary"]["six_feature_model"]
    return {
        "model_name": f"6-Feature ({six_feature_model['features_count']} features)",
        "features_count": six_feature_model["features_count"],
        "test_auc": round(six_feature_model["test_auc"], 2),
        "test_accuracy": round(six_feature_model["test_accuracy"], 2),
        "test_f1": round(six_feature_model["test_f1"], 2),
    }


def get_all_models_comparison() -> Dict[str, Any]:
    """
    Return comparison data for all 3 models (Base 25, 10-Feature, 6-Feature).
    """
    training_results = _load_results()
    models = [_model_details(model_result) for model_result in training_results["comparison"]]
    return {"models": models, "summary": training_results["summary"]}
