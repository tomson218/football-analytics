"""
to_star_schema.py — Turn the snowflake of an existing warehouse into a star.
dim_country is linked to fact_matches instead of to dim_team and dim_division.
New databases do not need it: the tables in tables/ already form a star.

Run once from the backend/ directory, after rename_keys_to_ids:
    python -m database.migrations.to_star_schema
"""
from database.migrations.runner import run_migration

# dim_team and dim_division keep the country code and name, so removing country_id loses no data
STATEMENTS = [
    ("add fact_matches.country_id", "ALTER TABLE fact_matches ADD COLUMN country_id INT AFTER season_id"),
    ("fill fact_matches.country_id", """
        UPDATE fact_matches AS f
        JOIN dim_division AS dv ON f.division_id = dv.division_id
        JOIN dim_country AS c ON dv.country_code = c.country_code
        SET f.country_id = c.country_id
    """),
    ("require fact_matches.country_id", "ALTER TABLE fact_matches MODIFY COLUMN country_id INT NOT NULL"),
    ("link fact_matches to dim_country", """
        ALTER TABLE fact_matches
        ADD INDEX idx_country (country_id),
        ADD FOREIGN KEY (country_id) REFERENCES dim_country(country_id)
    """),
    ("unlink dim_team from dim_country", "ALTER TABLE dim_team DROP FOREIGN KEY dim_team_ibfk_1"),
    ("remove dim_team.country_id", "ALTER TABLE dim_team DROP COLUMN country_id"),
    ("unlink dim_division from dim_country", "ALTER TABLE dim_division DROP FOREIGN KEY dim_division_ibfk_1"),
    ("remove dim_division.country_id", "ALTER TABLE dim_division DROP COLUMN country_id"),
]


if __name__ == "__main__":
    run_migration(STATEMENTS)
