"""
elo_loader.py — Loads Elo time series from v_elo_timeseries view in football_dw.
Used by charts/elo_time_series.py module.
"""
import pandas as pd
from .read_sql import read_sql_to_df


def load_elo_timeseries_df() -> pd.DataFrame:
    """
    Loads Elo time series from v_elo_timeseries view in football_dw data warehouse.
    Returns DataFrame with columns: MatchDate, club, elo.
    """
    df = read_sql_to_df("SELECT v.* FROM v_elo_timeseries AS v")
    df['elo'] = pd.to_numeric(df['elo'], errors='coerce')
    df['MatchDate'] = pd.to_datetime(df['MatchDate'])
    return df
