"""
model_metrics.py — Model metrics from results/model_comparison.json.
Metrics of the 6-feature model used by the API, and the comparison of all 3 models.
"""
import json
from common.constants import MODEL_COMPARISON_PATH


def load_results():
    """Read the training results from model_comparison.json."""
    with open(MODEL_COMPARISON_PATH, "r") as file:
        return json.load(file)


def get_model_metrics():
    """Test AUC, accuracy and F1 of the 6-feature model, rounded to 2 decimals."""
    six = load_results()["summary"]["six_feature_model"]
    return {
        "model_name": f"6-Feature ({six['features_count']} features)",
        "features_count": six["features_count"],
        "test_auc": round(six["test_auc"], 2),
        "test_accuracy": round(six["test_accuracy"], 2),
        "test_f1": round(six["test_f1"], 2),
    }


def get_all_models_comparison():
    """Results of all 3 models (Base 25, 10-Feature, 6-Feature) for the API."""
    results = load_results()
    models = []
    for model in results["comparison"]:
        # most important feature first
        importance = sorted(model["feature_importance"].items(), key=lambda item: item[1], reverse=True)
        models.append({
            "model_name": model["model_name"],
            "features_count": model["features_count"],
            "features": model["features"],
            "validation_metrics": {name: round(value, 4) for name, value in model["validation_metrics"].items()},
            "test_metrics": {name: round(value, 4) for name, value in model["test_metrics"].items()},
            "feature_importance": {name: round(value, 2) for name, value in importance},
        })
    return {"models": models, "summary": results["summary"]}
