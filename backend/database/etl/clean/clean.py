"""
clean.py — Clean match data in memory before loading the data warehouse.
Invalid values are replaced column by column; records without a result are dropped.
"""
import pandas as pd
from common.columns import convert_to_int, convert_to_numeric
from common.constants import (
    KEY_COLS, MATCH_STATS_COLS, MAX_FORM3_POINTS, MAX_FORM5_POINTS, MIN_FORM_POINTS,
    NUMERIC_COLS, ODDS_COLS, PROB_COLS,
)


def rounded_mean(series):
    """Return the mean of a column rounded to an integer.

    Args:
        series: Column of numbers.
    """
    return int(round(series.mean()))


def replace_invalid(df, cols, fill, is_valid=pd.Series.notna):
    """Replace values in `cols` failing `is_valid` with `fill(column)`.

    Args:
        df: DataFrame to change.
        cols: Names of the columns.
        fill: Function that returns the replacement value for a column.
        is_valid: Function that returns a mask of the valid values.
    """
    for col in cols:
        df.loc[~is_valid(df[col]), col] = fill(df[col])


def is_within(low, high):
    """Build a check for values inside [low, high]; missing values fail it.

    Args:
        low: Lowest allowed value.
        high: Highest allowed value.
    """
    return lambda series: series.between(low, high)


def is_at_least(minimum):
    """Build a check for values >= minimum; missing values fail it.

    Args:
        minimum: Lowest allowed value.
    """
    return lambda series: series >= minimum


def clean_elo(df):
    """Replace missing Elo ratings with the column mean.

    Args:
        df: Matches.
    """
    replace_invalid(df, ['HomeElo', 'AwayElo'], pd.Series.mean)


def clean_form(df, cols, max_points):
    """Replace form points outside the allowed range with the rounded mean.

    Args:
        df: Matches.
        cols: Form columns.
        max_points: Highest possible number of points.
    """
    replace_invalid(df, cols, rounded_mean, is_within(MIN_FORM_POINTS, max_points))
    convert_to_int(df, cols)


def clean_match_stats(df):
    """Replace missing match statistics with the rounded mean.

    Args:
        df: Matches.
    """
    replace_invalid(df, MATCH_STATS_COLS, rounded_mean)
    convert_to_int(df, MATCH_STATS_COLS)


def clean_odds(df):
    """Replace missing odds and odds below 1 with the column median.

    Args:
        df: Matches.
    """
    replace_invalid(df, ODDS_COLS, pd.Series.median, is_at_least(1.0))


def clean_handicap(df):
    """Replace missing handicap values and negative handicap odds with the column mean.

    Args:
        df: Matches.
    """
    replace_invalid(df, ['HandiSize'], pd.Series.mean)
    replace_invalid(df, ['HandiHome', 'HandiAway'], pd.Series.mean, is_at_least(0))


def clean_probabilities(df):
    """Replace probabilities outside the allowed range with the column median.

    Args:
        df: Matches.
    """
    replace_invalid(df, PROB_COLS, pd.Series.median, is_within(0.0001, 0.9999))


def clean_columns(df):
    """Replace the invalid values of every column group.

    Args:
        df: Matches.
    """
    clean_elo(df)
    clean_form(df, ['Form3Home', 'Form3Away'], MAX_FORM3_POINTS)
    clean_form(df, ['Form5Home', 'Form5Away'], MAX_FORM5_POINTS)
    clean_match_stats(df)
    clean_odds(df)
    clean_handicap(df)
    clean_probabilities(df)


def print_clean_summary(df_matches, df_elo):
    """Print how many matches and Elo records are left after cleaning.

    Args:
        df_matches: Matches.
        df_elo: Elo ratings.
    """
    print(f'   After cleaning: {len(df_matches)} matches.')
    print(f'   Elo data in raw_eloRatings (DW): {len(df_elo)} records.')


def clean(df_matches, df_elo):
    """Main clean function — returns cleaned DataFrames.

    Args:
        df_matches: Matches.
        df_elo: Elo ratings.
    """
    print('3. Cleaning data...')
    convert_to_numeric(df_matches, NUMERIC_COLS)
    clean_columns(df_matches)
    df_matches = df_matches.dropna(subset=KEY_COLS, how='any')
    print_clean_summary(df_matches, df_elo)
    return df_matches, df_elo
