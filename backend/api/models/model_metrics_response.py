from pydantic import BaseModel


class ModelMetricsResponse(BaseModel):
    """Test metrics of the production model."""
    model_name: str
    features_count: int
    test_auc: float
    test_accuracy: float
    test_f1: float
