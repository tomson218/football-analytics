"""
clean.py — Clean the match data in memory before it goes to the data warehouse.
Wrong or missing values are replaced column by column, matches without a result are dropped.
"""
from common.columns import convert_to_int, convert_to_numeric
from common.constants import (
    REQUIRED_COLUMNS, MATCH_STATS_COLUMNS, MAX_FORM3_POINTS, MAX_FORM5_POINTS, MIN_FORM_POINTS,
    NUMERIC_COLUMNS, ODDS_COLUMNS, PROB_COLUMNS,
)


def clean_elo(matches):
    """Missing Elo ratings -> mean of the column."""
    for column in ['HomeElo', 'AwayElo']:
        matches[column] = matches[column].fillna(matches[column].mean())


def clean_form(matches, columns, max_points):
    """Form points outside 0..max_points (or missing) -> rounded mean, then convert to int."""
    for column in columns:
        mean = int(round(matches[column].mean()))
        is_valid = matches[column].between(MIN_FORM_POINTS, max_points)
        matches.loc[~is_valid, column] = mean
    convert_to_int(matches, columns)


def clean_match_stats(matches):
    """Missing shots, fouls, corners and cards -> rounded mean, then convert to int."""
    for column in MATCH_STATS_COLUMNS:
        mean = int(round(matches[column].mean()))
        matches[column] = matches[column].fillna(mean)
    convert_to_int(matches, MATCH_STATS_COLUMNS)


def clean_odds(matches):
    """Odds below 1 (or missing) -> median of the column."""
    for column in ODDS_COLUMNS:
        median = matches[column].median()
        matches.loc[~(matches[column] >= 1.0), column] = median


def clean_handicap(matches):
    """Missing handicap size -> mean; negative (or missing) handicap odds -> mean."""
    matches['HandiSize'] = matches['HandiSize'].fillna(matches['HandiSize'].mean())
    for column in ['HandiHome', 'HandiAway']:
        mean = matches[column].mean()
        matches.loc[~(matches[column] >= 0), column] = mean


def clean_probabilities(matches):
    """Probabilities outside 0.0001..0.9999 (or missing) -> median of the column."""
    for column in PROB_COLUMNS:
        median = matches[column].median()
        is_valid = matches[column].between(0.0001, 0.9999)
        matches.loc[~is_valid, column] = median


def clean(matches, elo_ratings):
    """Main clean function, returns the cleaned matches and Elo ratings."""
    print('3. Cleaning data...')
    convert_to_numeric(matches, NUMERIC_COLUMNS)

    clean_elo(matches)
    clean_form(matches, ['Form3Home', 'Form3Away'], MAX_FORM3_POINTS)
    clean_form(matches, ['Form5Home', 'Form5Away'], MAX_FORM5_POINTS)
    clean_match_stats(matches)
    clean_odds(matches)
    clean_handicap(matches)
    clean_probabilities(matches)

    # matches without a result or teams can't be used
    matches = matches.dropna(subset=REQUIRED_COLUMNS, how='any')

    print(f'   After cleaning: {len(matches)} matches.')
    print(f'   Elo data in raw_eloRatings (DW): {len(elo_ratings)} records.')
    return matches, elo_ratings
