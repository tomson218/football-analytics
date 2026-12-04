"""
fact_matches.py — Central fact table of the data warehouse (match).
 
Contains all match metrics: Elo, form, goals, statistics, odds, handicaps,
model probabilities. The center of the star: the only table with foreign keys
to the 5 dimensions. Dimensions never point to each other.
"""

from common.constants import MATCH_RESULTS, MAX_FORM3_POINTS, MAX_FORM5_POINTS, MIN_FORM_POINTS
from common.sql import to_sql_list

SQL = f"""
CREATE TABLE IF NOT EXISTS fact_matches (
    match_id           INT AUTO_INCREMENT PRIMARY KEY,
    date_id            INT NOT NULL,
    home_team_id       INT NOT NULL,
    away_team_id       INT NOT NULL,
    division_id        INT NOT NULL,
    season_id          INT NOT NULL,
    country_id         INT NOT NULL,

    -- Measures: Elo
    home_elo           DECIMAL(6, 2),
    away_elo           DECIMAL(6, 2),

    -- Measures: Form
    form3_home         INT CONSTRAINT chk_fact_matches_form3_home CHECK (form3_home BETWEEN {MIN_FORM_POINTS} AND {MAX_FORM3_POINTS}),
    form5_home         INT CONSTRAINT chk_fact_matches_form5_home CHECK (form5_home BETWEEN {MIN_FORM_POINTS} AND {MAX_FORM5_POINTS}),
    form3_away         INT CONSTRAINT chk_fact_matches_form3_away CHECK (form3_away BETWEEN {MIN_FORM_POINTS} AND {MAX_FORM3_POINTS}),
    form5_away         INT CONSTRAINT chk_fact_matches_form5_away CHECK (form5_away BETWEEN {MIN_FORM_POINTS} AND {MAX_FORM5_POINTS}),

    -- Measures: Results (goals)
    ft_home_goals      INT,
    ft_away_goals      INT,
    ft_result          CHAR(1) CONSTRAINT chk_fact_matches_ft_result CHECK (ft_result COLLATE utf8mb4_bin IN ({to_sql_list(MATCH_RESULTS)})),  -- H / D / A
    ht_home_goals      INT,
    ht_away_goals      INT,
    ht_result          CHAR(1) CONSTRAINT chk_fact_matches_ht_result CHECK (ht_result COLLATE utf8mb4_bin IN ({to_sql_list(MATCH_RESULTS)})),  -- H / D / A

    -- Measures: Match statistics
    home_shots         INT,
    away_shots         INT,
    home_target        INT,
    away_target        INT,
    home_fouls         INT,
    away_fouls         INT,
    home_corners       INT,
    away_corners       INT,
    home_yellow        INT,
    away_yellow        INT,
    home_red           INT,
    away_red           INT,

    -- Measures: Odds (1X2)
    odd_home           DECIMAL(5, 2),
    odd_draw           DECIMAL(5, 2),
    odd_away           DECIMAL(5, 2),
    max_home           DECIMAL(5, 2),
    max_draw           DECIMAL(5, 2),
    max_away           DECIMAL(5, 2),

    -- Measures: Over/Under 2.5 odds
    odd_over_25        DECIMAL(5, 2),
    odd_under_25       DECIMAL(5, 2),
    max_over_25        DECIMAL(5, 2),
    max_under_25       DECIMAL(5, 2),

    -- Measures: Handicap
    handi_size         DECIMAL(3, 1),
    handi_home         DECIMAL(5, 2),
    handi_away         DECIMAL(5, 2),

    -- Measures: Model probabilities
    c_lth              DECIMAL(6, 4),
    c_lta              DECIMAL(6, 4),
    c_vhd              DECIMAL(6, 4),
    c_vad              DECIMAL(6, 4),
    c_htb              DECIMAL(6, 4),
    c_phb              DECIMAL(6, 4),

    -- Indexes for faster analytical queries
    INDEX idx_date (date_id),
    INDEX idx_season (season_id),
    INDEX idx_division (division_id),
    INDEX idx_country (country_id),
    INDEX idx_home_team (home_team_id),
    INDEX idx_away_team (away_team_id),

    FOREIGN KEY (date_id) REFERENCES dim_date(date_id),
    FOREIGN KEY (home_team_id) REFERENCES dim_team(team_id),
    FOREIGN KEY (away_team_id) REFERENCES dim_team(team_id),
    FOREIGN KEY (division_id) REFERENCES dim_division(division_id),
    FOREIGN KEY (season_id) REFERENCES dim_season(season_id),
    FOREIGN KEY (country_id) REFERENCES dim_country(country_id)
) ENGINE=InnoDB;
"""
