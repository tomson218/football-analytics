"""
views/__init__.py — Collects all SQL view definitions for the data warehouse.

Each view in a separate file. Views are created after tables,
so they must be executed after TABLES.
"""

from views.v_matches_enriched import SQL as v_matches_enriched_sql
from views.v_matches_ml import SQL as v_matches_ml_sql
from views.v_elo_timeseries import SQL as v_elo_timeseries_sql
from views.v_data_stats import SQL as v_data_stats_sql

VIEWS = [
    v_matches_enriched_sql,
    v_matches_ml_sql,
    v_elo_timeseries_sql,
    v_data_stats_sql,
]
