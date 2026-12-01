"""
dim_date.py — Date dimension (full date dimension).
 
Contains attributes: year, quarter, month, day, day of week, season, weekend/weekday.
Id is YYYYMMDD (e.g. 20200815).
"""

from common.constants import (
    BOOLEANS, DAY_NAMES, MAX_DAY_OF_MONTH, MAX_DAY_OF_WEEK, MAX_MONTH,
    MAX_QUARTER, MIN_DAY_OF_MONTH, MIN_DAY_OF_WEEK, MIN_MONTH, MIN_QUARTER,
    MONTH_NAMES,
)
from common.sql import to_sql_list

SQL = f"""
CREATE TABLE IF NOT EXISTS dim_date (
    date_id            INT          NOT NULL PRIMARY KEY,  -- YYYYMMDD
    full_date          DATE         NOT NULL,
    year               INT          NOT NULL,
    quarter            INT          NOT NULL CONSTRAINT chk_dim_date_quarter CHECK (quarter BETWEEN {MIN_QUARTER} AND {MAX_QUARTER}),
    month              INT          NOT NULL CONSTRAINT chk_dim_date_month CHECK (month BETWEEN {MIN_MONTH} AND {MAX_MONTH}),
    day                INT          NOT NULL CONSTRAINT chk_dim_date_day CHECK (day BETWEEN {MIN_DAY_OF_MONTH} AND {MAX_DAY_OF_MONTH}),
    day_of_week        INT          NOT NULL CONSTRAINT chk_dim_date_day_of_week CHECK (day_of_week BETWEEN {MIN_DAY_OF_WEEK} AND {MAX_DAY_OF_WEEK}),  -- 0=Mon, 6=Sun
    day_name           VARCHAR(20)  NOT NULL CONSTRAINT chk_dim_date_day_name CHECK (day_name COLLATE utf8mb4_bin IN ({to_sql_list(DAY_NAMES)})),
    month_name         VARCHAR(20)  NOT NULL CONSTRAINT chk_dim_date_month_name CHECK (month_name COLLATE utf8mb4_bin IN ({to_sql_list(MONTH_NAMES)})),
    season_name        VARCHAR(10),                        -- e.g. '2020/21'
    is_weekend         TINYINT(1)   NOT NULL CONSTRAINT chk_dim_date_is_weekend CHECK (is_weekend IN ({to_sql_list(BOOLEANS)})),  -- 1 = Sat/Sun
    is_weekday         TINYINT(1)   NOT NULL CONSTRAINT chk_dim_date_is_weekday CHECK (is_weekday IN ({to_sql_list(BOOLEANS)}))  -- 1 = Mon-Fri
) ENGINE=InnoDB;
"""
