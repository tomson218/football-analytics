"""
elo_loader.py — Loads Elo time series from v_elo_timeseries view in football_dw.
Used by charts/elo_time_series.py module.
"""
import pandas as pd
from .read_sql import read_sql_to_dataframe


def load_elo_timeseries() -> pd.DataFrame:
    """
    Loads Elo time series from v_elo_timeseries view in football_dw data warehouse.
    Returns DataFrame with columns: MatchDate, club, elo.
    """
    elo_ratings = read_sql_to_dataframe("SELECT v.* FROM v_elo_timeseries AS v")
    elo_ratings['elo'] = pd.to_numeric(elo_ratings['elo'], errors='coerce')
    elo_ratings['MatchDate'] = pd.to_datetime(elo_ratings['MatchDate'])
    return elo_ratings
