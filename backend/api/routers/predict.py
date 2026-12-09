"""
routers/predict.py — /predict/* endpoints.
Feature importance, model metrics and HomeNoLose prediction with the trained CatBoost model.
"""
from fastapi import APIRouter, HTTPException
from ..models import (
    DataStatsResponse, FeatureImportanceResponse, ModelMetricsResponse,
    OddsPredictionRequest, OddsPredictionResponse,
)
from ..services.prediction import data_stats, feature_importance, model_metrics, predict

router = APIRouter(prefix="/predict", tags=["predict"])

# shown in Swagger for every endpoint
SERVER_ERROR = {500: {"description": "Unexpected error, e.g. the model file or the database is unavailable."}}


@router.get(
    "/feature-importance",
    response_model=FeatureImportanceResponse,
    summary="Feature importance of the production model",
    responses={
        200: {"content": {"application/json": {"example": {
            "odd_home": 25.5, "odd_away": 9.4, "max_away": 27.6,
            "handi_size": 7.8, "max_home": 11.7, "max_draw": 18.0,
        }}}},
        **SERVER_ERROR,
    },
)
def get_feature_importance():
    """
    Return the feature importance percentages for the 6 features
    used in the production model (HomeNoLose prediction).
    All 6 features are provided by the user: 5 odds and the Asian Handicap (HandiSize).
    """
    try:
        return feature_importance.get_feature_importance()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get(
    "/model-metrics",
    response_model=ModelMetricsResponse,
    summary="Test metrics of the production model",
    responses={
        200: {"content": {"application/json": {"example": {
            "model_name": "6-Feature (6 features)", "features_count": 6,
            "test_auc": 0.72, "test_accuracy": 0.71, "test_f1": 0.8,
        }}}},
        **SERVER_ERROR,
    },
)
def get_model_metrics():
    """
    Return the API model metrics (AUC, accuracy, F1)
    loaded from model_comparison.json.
    """
    try:
        return model_metrics.get_model_metrics()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get(
    "/models-comparison",
    summary="Compare the 3 CatBoost models",
    responses={
        200: {"content": {"application/json": {"example": {
            "models": [{
                "model_name": "6-Feature (top 6)",
                "features_count": 6,
                "features": ["OddHome", "OddAway", "MaxAway", "HandiSize", "MaxHome", "MaxDraw"],
                "validation_metrics": {"AUC": 0.7509, "Accuracy": 0.7285, "Precision": 0.7602, "Recall": 0.8814, "Logloss": 0.5353},
                "test_metrics": {"AUC": 0.7158, "Accuracy": 0.7115, "F1": 0.8038, "Logloss": 0.5645},
                "feature_importance": {"MaxAway": 27.56, "OddHome": 25.51, "MaxDraw": 18.03, "MaxHome": 11.7, "OddAway": 9.37, "HandiSize": 7.83},
            }],
            "summary": {
                "six_feature_model": {
                    "features_count": 6,
                    "features": ["OddHome", "OddAway", "MaxAway", "HandiSize", "MaxHome", "MaxDraw"],
                    "test_auc": 0.7158, "test_accuracy": 0.7115, "test_f1": 0.8038,
                },
            },
        }}}},
        **SERVER_ERROR,
    },
)
def get_models_comparison():
    """
    Return comparison data for all 3 CatBoost models:
    - Base (25 features): full model with all features
    - 10-Feature: top 10 features by importance
    - 6-Feature: top 6 features by importance (used in production)

    Each model includes validation metrics, test metrics, and feature importance.
    """
    try:
        return model_metrics.get_all_models_comparison()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post(
    "/home-no-lose",
    response_model=OddsPredictionResponse,
    summary="Predict whether the home team avoids defeat",
    responses={**SERVER_ERROR, 422: {"description": "A field is missing or outside its allowed range."}},
)
def predict_home_no_lose(request: OddsPredictionRequest):
    """
    Predict the probability that the home team will not lose (win or draw)
    based on betting odds using the trained CatBoost model (6-feature model).
    Uses 5 odds and the Asian Handicap (HandiSize) provided by the user.
    """
    # the model uses the CamelCase names from the dataset
    features = {
        'OddHome': request.odd_home,
        'OddAway': request.odd_away,
        'MaxHome': request.max_home,
        'MaxDraw': request.max_draw,
        'MaxAway': request.max_away,
        'HandiSize': request.handi_size,
    }
    try:
        return OddsPredictionResponse(**predict.predict_home_no_lose(features))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get(
    "/data-stats",
    response_model=DataStatsResponse,
    summary="Size of the data warehouse",
    responses={
        200: {"content": {"application/json": {"example": {
            "total_matches": 8621, "total_leagues": 5,
            "season_start": "2020/21", "season_end": "2024/25",
        }}}},
        **SERVER_ERROR,
    },
)
def get_data_stats():
    """
    Return dynamic dataset statistics from the data warehouse:
    total matches, total leagues, and season range.
    """
    try:
        return data_stats.get_data_stats()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
