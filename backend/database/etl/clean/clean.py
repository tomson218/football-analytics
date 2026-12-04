"""
clean.py — Clean match data in memory before loading the data warehouse.
Invalid values are replaced column by column; records without a result are dropped.
"""
import pandas as pd
from common.columns import convert_to_int, convert_to_numeric
from common.constants import (
    REQUIRED_COLUMNS, MATCH_STATS_COLUMNS, MAX_FORM3_POINTS, MAX_FORM5_POINTS, MIN_FORM_POINTS,
    NUMERIC_COLUMNS, ODDS_COLUMNS, PROB_COLUMNS,
)


def rounded_mean(column_values):
    """Return the mean of a column rounded to an integer.

    Args:
        column_values: Column of numbers.
    """
    return int(round(column_values.mean()))


def replace_invalid(matches, columns, get_replacement, is_valid=pd.Series.notna):
    """Replace values in `columns` failing `is_valid` with `get_replacement(column)`.

    Args:
        matches: DataFrame to change.
        columns: Names of the columns.
        get_replacement: Function that returns the replacement value for a column.
        is_valid: Function that returns a mask of the valid values.
    """
    for column in columns:
        matches.loc[~is_valid(matches[column]), column] = get_replacement(matches[column])


def is_within(minimum, maximum):
    """Build a check for values inside [low, high]; missing values fail it.

    Args:
        minimum: Lowest allowed value.
        maximum: Highest allowed value.
    """
    return lambda column_values: column_values.between(minimum, maximum)


def is_at_least(minimum):
    """Build a check for values >= minimum; missing values fail it.

    Args:
        minimum: Lowest allowed value.
    """
    return lambda column_values: column_values >= minimum


def clean_elo(matches):
    """Replace missing Elo ratings with the column mean.

    Args:
        matches: Matches.
    """
    replace_invalid(matches, ['HomeElo', 'AwayElo'], pd.Series.mean)


def clean_form(matches, columns, max_points):
    """Replace form points outside the allowed range with the rounded mean.

    Args:
        matches: Matches.
        columns: Form columns.
        max_points: Highest possible number of points.
    """
    replace_invalid(matches, columns, rounded_mean, is_within(MIN_FORM_POINTS, max_points))
    convert_to_int(matches, columns)


def clean_match_stats(matches):
    """Replace missing match statistics with the rounded mean.

    Args:
        matches: Matches.
    """
    replace_invalid(matches, MATCH_STATS_COLUMNS, rounded_mean)
    convert_to_int(matches, MATCH_STATS_COLUMNS)


def clean_odds(matches):
    """Replace missing odds and odds below 1 with the column median.

    Args:
        matches: Matches.
    """
    replace_invalid(matches, ODDS_COLUMNS, pd.Series.median, is_at_least(1.0))


def clean_handicap(matches):
    """Replace missing handicap values and negative handicap odds with the column mean.

    Args:
        matches: Matches.
    """
    replace_invalid(matches, ['HandiSize'], pd.Series.mean)
    replace_invalid(matches, ['HandiHome', 'HandiAway'], pd.Series.mean, is_at_least(0))


def clean_probabilities(matches):
    """Replace probabilities outside the allowed range with the column median.

    Args:
        matches: Matches.
    """
    replace_invalid(matches, PROB_COLUMNS, pd.Series.median, is_within(0.0001, 0.9999))


def clean_columns(matches):
    """Replace the invalid values of every column group.

    Args:
        matches: Matches.
    """
    clean_elo(matches)
    clean_form(matches, ['Form3Home', 'Form3Away'], MAX_FORM3_POINTS)
    clean_form(matches, ['Form5Home', 'Form5Away'], MAX_FORM5_POINTS)
    clean_match_stats(matches)
    clean_odds(matches)
    clean_handicap(matches)
    clean_probabilities(matches)


def print_clean_summary(matches, elo_ratings):
    """Print how many matches and Elo records are left after cleaning.

    Args:
        matches: Matches.
        elo_ratings: Elo ratings.
    """
    print(f'   After cleaning: {len(matches)} matches.')
    print(f'   Elo data in raw_eloRatings (DW): {len(elo_ratings)} records.')


def clean(matches, elo_ratings):
    """Main clean function — returns cleaned DataFrames.

    Args:
        matches: Matches.
        elo_ratings: Elo ratings.
    """
    print('3. Cleaning data...')
    convert_to_numeric(matches, NUMERIC_COLUMNS)
    clean_columns(matches)
    matches = matches.dropna(subset=REQUIRED_COLUMNS, how='any')
    print_clean_summary(matches, elo_ratings)
    return matches, elo_ratings
