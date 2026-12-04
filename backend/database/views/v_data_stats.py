"""
v_data_stats.py — Size of the data warehouse: match count, league count and season range.

Used by: api/services/prediction/data_stats.py.
"""

SQL = """
CREATE OR REPLACE VIEW v_data_stats AS
SELECT
    COUNT(*)                         AS total_matches,
    COUNT(DISTINCT dv.division_code) AS total_leagues,
    MIN(dt.season_name)              AS season_start,
    MAX(dt.season_name)              AS season_end
FROM fact_matches AS f
JOIN dim_division AS dv ON f.division_id = dv.division_id
JOIN dim_date AS dt ON f.date_id = dt.date_id
"""
