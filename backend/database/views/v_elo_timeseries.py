"""
v_elo_timeseries.py — Elo rating of each club over time.

Used by: statistical_analysis/data_loaders/elo_loader.py.
"""

SQL = """
CREATE OR REPLACE VIEW v_elo_timeseries AS
SELECT
    re.date AS MatchDate,
    re.club AS club,
    re.elo  AS elo
FROM raw_eloRatings AS re
"""
