from pydantic import BaseModel


class FeatureImportanceResponse(BaseModel):
    """Importance of each feature of the production model, in percent."""
    odd_home: float
    odd_away: float
    max_home: float
    max_draw: float
    max_away: float
    handi_size: float
