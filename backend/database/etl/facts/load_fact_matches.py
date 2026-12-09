"""
load_fact_matches.py — Load fact_matches from the cleaned matches.
"""
import pandas as pd
from batching import in_batches
from common.constants import DEFAULT_COUNTRY, DIVISION_TO_COUNTRY, BATCH_SIZE


def safe_float(value):
    """float, or None if the value is missing."""
    return None if pd.isna(value) else float(value)


def safe_int(value):
    """int, or 0 if the value is missing."""
    return 0 if pd.isna(value) else int(value)


def safe_str(value):
    """str, or None if the value is missing."""
    return None if pd.isna(value) else str(value)


ID_COLUMNS = ['date_id', 'home_team_id', 'away_team_id', 'division_id', 'season_id', 'country_id']

# fact_matches column -> (column in the cleaned DataFrame, converter)
MEASURES = {
    'home_elo': ('HomeElo', safe_float),
    'away_elo': ('AwayElo', safe_float),
    'form3_home': ('Form3Home', safe_int),
    'form5_home': ('Form5Home', safe_int),
    'form3_away': ('Form3Away', safe_int),
    'form5_away': ('Form5Away', safe_int),
    'ft_home_goals': ('FTHome', safe_int),
    'ft_away_goals': ('FTAway', safe_int),
    'ft_result': ('FTResult', safe_str),
    'ht_home_goals': ('HTHome', safe_int),
    'ht_away_goals': ('HTAway', safe_int),
    'ht_result': ('HTResult', safe_str),
    'home_shots': ('HomeShots', safe_int),
    'away_shots': ('AwayShots', safe_int),
    'home_target': ('HomeTarget', safe_int),
    'away_target': ('AwayTarget', safe_int),
    'home_fouls': ('HomeFouls', safe_int),
    'away_fouls': ('AwayFouls', safe_int),
    'home_corners': ('HomeCorners', safe_int),
    'away_corners': ('AwayCorners', safe_int),
    'home_yellow': ('HomeYellow', safe_int),
    'away_yellow': ('AwayYellow', safe_int),
    'home_red': ('HomeRed', safe_int),
    'away_red': ('AwayRed', safe_int),
    'odd_home': ('OddHome', safe_float),
    'odd_draw': ('OddDraw', safe_float),
    'odd_away': ('OddAway', safe_float),
    'max_home': ('MaxHome', safe_float),
    'max_draw': ('MaxDraw', safe_float),
    'max_away': ('MaxAway', safe_float),
    'odd_over_25': ('Over25', safe_float),
    'odd_under_25': ('Under25', safe_float),
    'max_over_25': ('MaxOver25', safe_float),
    'max_under_25': ('MaxUnder25', safe_float),
    'handi_size': ('HandiSize', safe_float),
    'handi_home': ('HandiHome', safe_float),
    'handi_away': ('HandiAway', safe_float),
    'c_lth': ('C_LTH', safe_float),
    'c_lta': ('C_LTA', safe_float),
    'c_vhd': ('C_VHD', safe_float),
    'c_vad': ('C_VAD', safe_float),
    'c_htb': ('C_HTB', safe_float),
    'c_phb': ('C_PHB', safe_float),
}

COLUMNS = ID_COLUMNS + list(MEASURES)
INSERT_SQL = (
    f"INSERT INTO fact_matches ({', '.join(COLUMNS)}) "
    f"VALUES ({', '.join(['%s'] * len(COLUMNS))})"
)


def parse_match_date(match):
    """Return the match date, or None if it is missing or not a date."""
    match_date = pd.to_datetime(match.get('MatchDate'), errors='coerce')
    if pd.isna(match_date):
        return None
    return match_date.date()


def build_fact_record(match, dimension_maps):
    """Return the fact_matches row of a match, or None if one of the dimension ids is not found."""
    match_date = parse_match_date(match)
    country_code = DIVISION_TO_COUNTRY.get(match['Division'], DEFAULT_COUNTRY)
    team_ids = dimension_maps['team_to_id']
    season_name = dimension_maps['date_to_season'].get(match_date)

    # same order as ID_COLUMNS
    ids = (
        dimension_maps['date_to_id'].get(match_date),
        team_ids.get((match['HomeTeam'], country_code)),
        team_ids.get((match['AwayTeam'], country_code)),
        dimension_maps['division_code_to_id'].get(match['Division']),
        dimension_maps['season_name_to_id'].get(season_name),
        dimension_maps['country_code_to_id'].get(country_code),
    )
    if None in ids:
        return None

    measures = tuple(convert(match.get(column)) for column, convert in MEASURES.values())
    return ids + measures


def build_fact_records(matches, dimension_maps):
    """Return the rows of all matches that have every dimension id."""
    records = []
    for match in matches.to_dict('records'):
        record = build_fact_record(match, dimension_maps)
        if record is not None:
            records.append(record)
    return records


def load_batches(connection, cursor, matches, dimension_maps):
    """Insert the matches batch by batch and return how many were inserted."""
    inserted = 0
    for batch in in_batches(matches, BATCH_SIZE):
        records = build_fact_records(batch, dimension_maps)
        if records:
            cursor.executemany(INSERT_SQL, records)
            connection.commit()
            inserted += len(records)
            print(f'   Loaded {inserted}/{len(matches)} matches.')
    return inserted


def load_fact_matches(connection, cursor, matches, dimension_maps):
    """STEP 10: Load fact_matches from the cleaned data."""
    print('10. Loading fact_matches...')
    inserted = load_batches(connection, cursor, matches, dimension_maps)
    print(f'   Total loaded {inserted} matches to fact_matches.')
