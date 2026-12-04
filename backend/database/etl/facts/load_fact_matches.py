"""
load_fact_matches.py — Load fact_matches from cleaned data.
"""
import pandas as pd
from batching import in_batches
from common.constants import DEFAULT_COUNTRY, DIVISION_TO_COUNTRY, BATCH_SIZE


def safe_float(value):
    """Convert a value to float; a missing value becomes None.

    Args:
        value: Value to convert.
    """
    return None if pd.isna(value) else float(value)


def safe_int(value):
    """Convert a value to int; a missing value becomes 0.

    Args:
        value: Value to convert.
    """
    return 0 if pd.isna(value) else int(value)


def safe_str(value):
    """Convert a value to str; a missing value becomes None.

    Args:
        value: Value to convert.
    """
    return None if pd.isna(value) else str(value)


def is_present(value):
    """Tell whether a value is not None.

    Args:
        value: Value to check.
    """
    return value is not None


def has_all_ids(dimension_ids):
    """Tell whether every dimension id was found.

    Args:
        dimension_ids: Dimension ids of a match.
    """
    return all(is_present(row_id) for row_id in dimension_ids)


ID_COLUMNS = ['date_id', 'home_team_id', 'away_team_id', 'division_id', 'season_id', 'country_id']

# fact_matches column -> (cleaned DataFrame column, converter)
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


def lookup_country_code(match):
    """Return the code of the country where the match was played.

    Args:
        match: Row of the matches.
    """
    return DIVISION_TO_COUNTRY.get(match['Division'], DEFAULT_COUNTRY)


def lookup_team_id(match, team_column, team_ids):
    """Return the id of the home or away team of a match, or None.

    Args:
        match: Row of the matches.
        team_column: Column with the team name: 'HomeTeam' or 'AwayTeam'.
        team_ids: Map of (team name, country code) to team ids.
    """
    return team_ids.get((match[team_column], lookup_country_code(match)))


def lookup_season_id(match_date, dimension_maps):
    """Return the id of the season a date belongs to, or None.

    Args:
        match_date: Date of the match.
        dimension_maps: Id maps returned by load_dimensions.
    """
    season_name = dimension_maps['date_to_season'].get(match_date)
    return dimension_maps['season_name_to_id'].get(season_name)


def lookup_ids(match, match_date, dimension_maps):
    """Return the dimension ids in ID_COLUMNS order; an id that is not found is None.

    Args:
        match: Row of the matches.
        match_date: Date of the match.
        dimension_maps: Id maps returned by load_dimensions.
    """
    team_ids = dimension_maps['team_to_id']
    return (
        dimension_maps['date_to_id'].get(match_date),
        lookup_team_id(match, 'HomeTeam', team_ids),
        lookup_team_id(match, 'AwayTeam', team_ids),
        dimension_maps['division_code_to_id'].get(match['Division']),
        lookup_season_id(match_date, dimension_maps),
        dimension_maps['country_code_to_id'].get(lookup_country_code(match)),
    )


def parse_match_date(match):
    """Return the match date, or None if it is missing or malformed.

    Args:
        match: Row of the matches.
    """
    match_date = pd.to_datetime(match.get('MatchDate'), errors='coerce')
    return match_date.date() if pd.notna(match_date) else None


def convert_measures(match):
    """Return the measures of a match in the column order of fact_matches.

    Args:
        match: Row of the matches.
    """
    return tuple(convert(match.get(column)) for column, convert in MEASURES.values())


def build_fact_record(match, dimension_maps):
    """Return the fact_matches record for a match, or None if a dimension id is missing.

    Args:
        match: Row of the matches.
        dimension_maps: Id maps returned by load_dimensions.
    """
    dimension_ids = lookup_ids(match, parse_match_date(match), dimension_maps)
    if has_all_ids(dimension_ids):
        return dimension_ids + convert_measures(match)
    return None


def build_fact_records(matches, dimension_maps):
    """Return the records of all matches that have every dimension id.

    Args:
        matches: Matches.
        dimension_maps: Id maps returned by load_dimensions.
    """
    records = [build_fact_record(match, dimension_maps) for match in matches.to_dict('records')]
    return [record for record in records if is_present(record)]


def insert_records(connection, cursor, records):
    """Insert the records into fact_matches and commit.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        records: Records in the column order of fact_matches.
    """
    cursor.executemany(INSERT_SQL, records)
    connection.commit()


def load_batches(connection, cursor, matches, dimension_maps):
    """Load all matches batch by batch and return the number of inserted records.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        matches: Matches.
        dimension_maps: Id maps returned by load_dimensions.
    """
    inserted = 0
    for batch in in_batches(matches, BATCH_SIZE):
        records = build_fact_records(batch, dimension_maps)
        if records:
            insert_records(connection, cursor, records)
            inserted += len(records)
            print(f'   Loaded {inserted}/{len(matches)} matches.')
    return inserted


def load_fact_matches(connection, cursor, matches, dimension_maps):
    """STEP 10: Load fact_matches from cleaned data.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        matches: Matches.
        dimension_maps: Id maps returned by load_dimensions.
    """
    print('10. Loading fact_matches...')
    inserted = load_batches(connection, cursor, matches, dimension_maps)
    print(f'   Total loaded {inserted} matches to fact_matches.')
