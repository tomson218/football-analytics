"""
dim_team.py — Team dimension (name, country, league, Elo).
 
Denormalized with country and Elo data. Supports SLOWL (Slowly Changing Dimensions)
for team history changes (e.g. league change).
"""

from common.constants import COUNTRY_CODES, CURRENT_RECORD, RECORD_TYPES
from common.sql import to_sql_list

SQL = f"""
CREATE TABLE IF NOT EXISTS dim_team (
    team_id           INT AUTO_INCREMENT PRIMARY KEY,
    name              VARCHAR(100) NOT NULL,
    country_code      VARCHAR(3) CONSTRAINT chk_dim_team_country_code CHECK (country_code COLLATE utf8mb4_bin IN ({to_sql_list(COUNTRY_CODES)})),
    country_name      VARCHAR(100),
    current_elo       DECIMAL(6, 2),
    record_type       VARCHAR(10) DEFAULT '{CURRENT_RECORD}' CONSTRAINT chk_dim_team_record_type CHECK (record_type COLLATE utf8mb4_bin IN ({to_sql_list(RECORD_TYPES)})),  -- SLOWL: current / historical
    valid_from        DATE,
    valid_to          DATE
) ENGINE=InnoDB;
"""
