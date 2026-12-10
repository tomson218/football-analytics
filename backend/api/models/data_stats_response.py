from pydantic import BaseModel


class DataStatsResponse(BaseModel):
    """Size of the data warehouse."""
    total_matches: int
    total_leagues: int
    season_start: str
    season_end: str
