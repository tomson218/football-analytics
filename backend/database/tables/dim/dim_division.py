"""
dim_division.py — League/division dimension (code, name, country).
 
Denormalized with country data for easier analytical queries.
"""

from common.constants import COUNTRY_CODES, TOP_LEAGUES
from common.sql import to_sql_list

SQL = f"""
CREATE TABLE IF NOT EXISTS dim_division (
    division_id       INT AUTO_INCREMENT PRIMARY KEY,
    division_code     VARCHAR(10) NOT NULL UNIQUE CONSTRAINT chk_dim_division_division_code CHECK (division_code COLLATE utf8mb4_bin IN ({to_sql_list(TOP_LEAGUES)})),
    name              VARCHAR(100),
    country_code      VARCHAR(3) CONSTRAINT chk_dim_division_country_code CHECK (country_code COLLATE utf8mb4_bin IN ({to_sql_list(COUNTRY_CODES)})),
    country_name      VARCHAR(100)
) ENGINE=InnoDB;
"""
