"""
add_checks.py — Add the CHECK constraints to a warehouse created before they existed.
New databases do not need it: the checks are part of the CREATE TABLE statements in tables/.

Run once from the backend/ directory:
    python -m database.migrations.add_checks
"""
from common.constants import (
    BOOLEANS, COUNTRY_CODES, DAY_NAMES, MATCH_RESULTS, MAX_DAY_OF_MONTH,
    MAX_DAY_OF_WEEK, MAX_FORM3_POINTS, MAX_FORM5_POINTS, MAX_MONTH, MAX_QUARTER,
    MIN_DAY_OF_MONTH, MIN_DAY_OF_WEEK, MIN_FORM_POINTS, MIN_MONTH, MIN_QUARTER,
    MONTH_NAMES, RECORD_TYPES, TOP_LEAGUES,
)
from common.sql import to_sql_list
from database.migrations.runner import run_migration

STATEMENTS = [
    f"ALTER TABLE dim_country ADD CONSTRAINT chk_dim_country_country_code CHECK (country_code COLLATE utf8mb4_bin IN ({to_sql_list(COUNTRY_CODES)}))",
    f"ALTER TABLE dim_division ADD CONSTRAINT chk_dim_division_division_code CHECK (division_code COLLATE utf8mb4_bin IN ({to_sql_list(TOP_LEAGUES)}))",
    f"ALTER TABLE dim_division ADD CONSTRAINT chk_dim_division_country_code CHECK (country_code COLLATE utf8mb4_bin IN ({to_sql_list(COUNTRY_CODES)}))",
    f"ALTER TABLE dim_team ADD CONSTRAINT chk_dim_team_country_code CHECK (country_code COLLATE utf8mb4_bin IN ({to_sql_list(COUNTRY_CODES)}))",
    f"ALTER TABLE dim_team ADD CONSTRAINT chk_dim_team_record_type CHECK (record_type COLLATE utf8mb4_bin IN ({to_sql_list(RECORD_TYPES)}))",
    f"ALTER TABLE dim_date ADD CONSTRAINT chk_dim_date_quarter CHECK (quarter BETWEEN {MIN_QUARTER} AND {MAX_QUARTER})",
    f"ALTER TABLE dim_date ADD CONSTRAINT chk_dim_date_month CHECK (month BETWEEN {MIN_MONTH} AND {MAX_MONTH})",
    f"ALTER TABLE dim_date ADD CONSTRAINT chk_dim_date_day CHECK (day BETWEEN {MIN_DAY_OF_MONTH} AND {MAX_DAY_OF_MONTH})",
    f"ALTER TABLE dim_date ADD CONSTRAINT chk_dim_date_day_of_week CHECK (day_of_week BETWEEN {MIN_DAY_OF_WEEK} AND {MAX_DAY_OF_WEEK})",
    f"ALTER TABLE dim_date ADD CONSTRAINT chk_dim_date_day_name CHECK (day_name COLLATE utf8mb4_bin IN ({to_sql_list(DAY_NAMES)}))",
    f"ALTER TABLE dim_date ADD CONSTRAINT chk_dim_date_month_name CHECK (month_name COLLATE utf8mb4_bin IN ({to_sql_list(MONTH_NAMES)}))",
    f"ALTER TABLE dim_date ADD CONSTRAINT chk_dim_date_is_weekend CHECK (is_weekend IN ({to_sql_list(BOOLEANS)}))",
    f"ALTER TABLE dim_date ADD CONSTRAINT chk_dim_date_is_weekday CHECK (is_weekday IN ({to_sql_list(BOOLEANS)}))",
    f"ALTER TABLE fact_matches ADD CONSTRAINT chk_fact_matches_form3_home CHECK (form3_home BETWEEN {MIN_FORM_POINTS} AND {MAX_FORM3_POINTS})",
    f"ALTER TABLE fact_matches ADD CONSTRAINT chk_fact_matches_form5_home CHECK (form5_home BETWEEN {MIN_FORM_POINTS} AND {MAX_FORM5_POINTS})",
    f"ALTER TABLE fact_matches ADD CONSTRAINT chk_fact_matches_form3_away CHECK (form3_away BETWEEN {MIN_FORM_POINTS} AND {MAX_FORM3_POINTS})",
    f"ALTER TABLE fact_matches ADD CONSTRAINT chk_fact_matches_form5_away CHECK (form5_away BETWEEN {MIN_FORM_POINTS} AND {MAX_FORM5_POINTS})",
    f"ALTER TABLE fact_matches ADD CONSTRAINT chk_fact_matches_ft_result CHECK (ft_result COLLATE utf8mb4_bin IN ({to_sql_list(MATCH_RESULTS)}))",
    f"ALTER TABLE fact_matches ADD CONSTRAINT chk_fact_matches_ht_result CHECK (ht_result COLLATE utf8mb4_bin IN ({to_sql_list(MATCH_RESULTS)}))",
]


def constraint_name(statement):
    """Return the name in `ALTER TABLE t ADD CONSTRAINT name ...`.

    Args:
        statement: SQL statement.
    """
    return statement.split()[5]


if __name__ == "__main__":
    run_migration([(constraint_name(statement), statement) for statement in STATEMENTS])
