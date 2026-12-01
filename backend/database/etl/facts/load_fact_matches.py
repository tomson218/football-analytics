"""
load_fact_matches.py — Load fact_matches from cleaned data.
"""
import pandas as pd
from batching import in_batches
from common.constants import DEFAULT_COUNTRY, DIVISION_TO_COUNTRY, BATCH_SIZE


def safe_float(val):
    """Convert a value to float; a missing value becomes None.

    Args:
        val: Value to convert.
    """
    return None if pd.isna(val) else float(val)


def safe_int(val):
    """Convert a value to int; a missing value becomes 0.

    Args:
        val: Value to convert.
    """
    return 0 if pd.isna(val) else int(val)


def safe_str(val):
    """Convert a value to str; a missing value becomes None.

    Args:
        val: Value to convert.
    """
    return None if pd.isna(val) else str(val)


def is_present(value):
    """Tell whether a value is not None.

    Args:
        value: Value to check.
    """
    return value is not None


def has_all_ids(ids):
    """Tell whether every dimension id was found.

    Args:
        ids: Dimension ids of a match.
    """
    return all(is_present(row_id) for row_id in ids)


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


def lookup_country_code(row):
    """Return the code of the country where the match was played.

    Args:
        row: Row of the matches.
    """
    return DIVISION_TO_COUNTRY.get(row['Division'], DEFAULT_COUNTRY)


def lookup_team_id(row, team_column, team_ids):
    """Return the id of the home or away team of a match, or None.

    Args:
        row: Row of the matches.
        team_column: Column with the team name: 'HomeTeam' or 'AwayTeam'.
        team_ids: Map of (team name, country code) to team ids.
    """
    return team_ids.get((row[team_column], lookup_country_code(row)))


def lookup_season_id(match_date, dimension_maps):
    """Return the id of the season a date belongs to, or None.

    Args:
        match_date: Date of the match.
        dimension_maps: Id maps returned by load_dimensions.
    """
    season_name = dimension_maps['date_to_season'].get(match_date)
    return dimension_maps['season_name_to_id'].get(season_name)


def lookup_ids(row, match_date, dimension_maps):
    """Return the dimension ids in ID_COLUMNS order; an id that is not found is None.

    Args:
        row: Row of the matches.
        match_date: Date of the match.
        dimension_maps: Id maps returned by load_dimensions.
    """
    team_ids = dimension_maps['team_to_id']
    return (
        dimension_maps['date_to_id'].get(match_date),
        lookup_team_id(row, 'HomeTeam', team_ids),
        lookup_team_id(row, 'AwayTeam', team_ids),
        dimension_maps['division_code_to_id'].get(row['Division']),
        lookup_season_id(match_date, dimension_maps),
        dimension_maps['country_code_to_id'].get(lookup_country_code(row)),
    )


def parse_match_date(row):
    """Return the match date, or None if it is missing or malformed.

    Args:
        row: Row of the matches.
    """
    match_date = pd.to_datetime(row.get('MatchDate'), errors='coerce')
    return match_date.date() if pd.notna(match_date) else None


def convert_measures(row):
    """Return the measures of a match in the column order of fact_matches.

    Args:
        row: Row of the matches.
    """
    return tuple(convert(row.get(col)) for col, convert in MEASURES.values())


def build_fact_record(row, dimension_maps):
    """Return the fact_matches record for a match, or None if a dimension id is missing.

    Args:
        row: Row of the matches.
        dimension_maps: Id maps returned by load_dimensions.
    """
    ids = lookup_ids(row, parse_match_date(row), dimension_maps)
    if has_all_ids(ids):
        return ids + convert_measures(row)
    return None


def build_fact_records(df, dimension_maps):
    """Return the records of all matches that have every dimension id.

    Args:
        df: Matches.
        dimension_maps: Id maps returned by load_dimensions.
    """
    records = [build_fact_record(row, dimension_maps) for _, row in df.iterrows()]
    return [record for record in records if is_present(record)]


def insert_records(cnx, cursor, records):
    """Insert the records into fact_matches and commit.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        records: Records in the column order of fact_matches.
    """
    cursor.executemany(INSERT_SQL, records)
    cnx.commit()


def load_batches(cnx, cursor, df_matches, dimension_maps):
    """Load all matches batch by batch and return the number of inserted records.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        df_matches: Matches.
        dimension_maps: Id maps returned by load_dimensions.
    """
    inserted = 0
    for batch in in_batches(df_matches, BATCH_SIZE):
        records = build_fact_records(batch, dimension_maps)
        if records:
            insert_records(cnx, cursor, records)
            inserted += len(records)
            print(f'   Loaded {inserted}/{len(df_matches)} matches.')
    return inserted


def load_fact_matches(cnx, cursor, df_matches, dimension_maps):
    """STEP 10: Load fact_matches from cleaned data.

    Args:
        cnx: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        df_matches: Matches.
        dimension_maps: Id maps returned by load_dimensions.
    """
    print('10. Loading fact_matches...')
    inserted = load_batches(cnx, cursor, df_matches, dimension_maps)
    print(f'   Total loaded {inserted} matches to fact_matches.')
