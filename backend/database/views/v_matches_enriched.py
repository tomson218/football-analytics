"""
v_matches_enriched.py — Full match view with dimensions (45 columns).
 
Used by: statistical_analysis/ (run_stats.py, visualisation_data.py).
Contains all match statistics with joined team names, league, and date.
"""

SQL = """
CREATE OR REPLACE VIEW v_matches_enriched AS
SELECT
    dv.division_code      AS Division,
    ht.name               AS HomeTeam,
    at.name               AS AwayTeam,
    f.home_elo            AS HomeElo,
    f.away_elo            AS AwayElo,
    f.form3_home          AS Form3Home,
    f.form5_home          AS Form5Home,
    f.form3_away          AS Form3Away,
    f.form5_away          AS Form5Away,
    f.ft_home_goals       AS FTHome,
    f.ft_away_goals       AS FTAway,
    f.ft_result           AS FTResult,
    f.ht_home_goals       AS HTHome,
    f.ht_away_goals       AS HTAway,
    f.ht_result           AS HTResult,
    f.home_shots          AS HomeShots,
    f.away_shots          AS AwayShots,
    f.home_target         AS HomeTarget,
    f.away_target         AS AwayTarget,
    f.home_fouls          AS HomeFouls,
    f.away_fouls          AS AwayFouls,
    f.home_corners        AS HomeCorners,
    f.away_corners        AS AwayCorners,
    f.home_yellow         AS HomeYellow,
    f.away_yellow         AS AwayYellow,
    f.home_red            AS HomeRed,
    f.away_red            AS AwayRed,
    f.odd_home            AS OddHome,
    f.odd_draw            AS OddDraw,
    f.odd_away            AS OddAway,
    f.max_home            AS MaxHome,
    f.max_draw            AS MaxDraw,
    f.max_away            AS MaxAway,
    f.odd_over_25         AS Over25,
    f.odd_under_25        AS Under25,
    f.max_over_25         AS MaxOver25,
    f.max_under_25        AS MaxUnder25,
    f.handi_size          AS HandiSize,
    f.handi_home          AS HandiHome,
    f.handi_away          AS HandiAway,
    f.c_lth               AS C_LTH,
    f.c_lta               AS C_LTA,
    f.c_vhd               AS C_VHD,
    f.c_vad               AS C_VAD,
    f.c_htb               AS C_HTB,
    f.c_phb               AS C_PHB,
    dt.full_date          AS MatchDate
FROM fact_matches AS f
JOIN dim_date AS dt ON f.date_id = dt.date_id
JOIN dim_division AS dv ON f.division_id = dv.division_id
JOIN dim_team AS ht ON f.home_team_id = ht.team_id
JOIN dim_team AS at ON f.away_team_id = at.team_id
"""
