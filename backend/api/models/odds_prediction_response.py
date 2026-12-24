from pydantic import BaseModel, Field


class OddsPredictionResponse(BaseModel):
    """Response from HomeNoLose prediction."""
    probability: float = Field(
        ...,
        description="Model probability that the home team does not lose (win or draw), from 0 to 1.",
        examples=[0.7412],
    )
    implied_probability: float = Field(
        ...,
        description="Probability of a home win or draw implied by the best odds: 1 / max_home + 1 / max_draw, at most 1. A bet on both results breaks even at it.",
        examples=[0.7986],
    )
    is_value_bet: bool = Field(
        ...,
        description="True when the model probability is higher than the implied probability.",
        examples=[False],
    )
