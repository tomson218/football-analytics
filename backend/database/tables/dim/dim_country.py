"""
dim_country.py — Country dimension (code, name).
 
Linked to fact_matches: the country where the match was played.
"""

from common.constants import COUNTRY_CODES
from common.sql import to_sql_list

SQL = f"""
CREATE TABLE IF NOT EXISTS dim_country (
    country_id        INT AUTO_INCREMENT PRIMARY KEY,
    country_code      VARCHAR(3)  NOT NULL UNIQUE CONSTRAINT chk_dim_country_country_code CHECK (country_code COLLATE utf8mb4_bin IN ({to_sql_list(COUNTRY_CODES)})),
    name              VARCHAR(100) NOT NULL
) ENGINE=InnoDB;
"""
