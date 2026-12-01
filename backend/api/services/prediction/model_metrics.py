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
    with open(MODEL_COMPARISON_PATH, "r") as f:
        return json.load(f)


def _rounded(metrics: Dict[str, float]) -> Dict[str, float]:
    """Round every metric to 4 decimals.

    Args:
        metrics: Map of metric names to values.
    """
    return {name: round(value, 4) for name, value in metrics.items()}


def _sorted_importance(importance: Dict[str, float]) -> Dict[str, float]:
    """Sort the features from the most to the least important, rounded to 2 decimals.

    Args:
        importance: Map of feature names to importance.
    """
    ordered = sorted(importance.items(), key=lambda item: item[1], reverse=True)
    return {name: round(value, 2) for name, value in ordered}


def _model_details(result: Dict[str, Any]) -> Dict[str, Any]:
    """Select and round the fields of one model for the API response.

    Args:
        result: Training results of one model.
    """
    return {
        "model_name": result["model_name"],
        "features_count": result["features_count"],
        "features": result["features"],
        "validation_metrics": _rounded(result["validation_metrics"]),
        "test_metrics": _rounded(result["test_metrics"]),
        "feature_importance": _sorted_importance(result["feature_importance"]),
    }


def get_model_metrics() -> Dict[str, Any]:
    """
    Load and return key model metrics from model_comparison.json.
    Returns a simplified dict with test AUC, accuracy, F1 for the 6-feature model.
    """
    six = _load_results()["summary"]["six_feature_model"]
    return {
        "model_name": f"6-Feature ({six['features_count']} features)",
        "features_count": six["features_count"],
        "test_auc": round(six["test_auc"], 2),
        "test_accuracy": round(six["test_accuracy"], 2),
        "test_f1": round(six["test_f1"], 2),
    }


def get_all_models_comparison() -> Dict[str, Any]:
    """
    Return comparison data for all 3 models (Base 25, 10-Feature, 6-Feature).
    """
    data = _load_results()
    models = [_model_details(result) for result in data["comparison"]]
    return {"models": models, "summary": data["summary"]}
