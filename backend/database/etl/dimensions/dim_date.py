"""
dim_date.py — Load dim_date with date attributes.
"""
from batching import insert_in_batches
from common.constants import BATCH_SIZE, DAY_NAMES, FIRST_WEEKEND_DAY, MONTH_NAMES
from id_map import fetch_id_map
from match_dates import each_day, match_date_range

INSERT_SQL = """
            INSERT INTO dim_date (
                date_id, full_date, year, quarter, month, day,
                day_of_week, day_name, month_name, season_name,
                is_weekend, is_weekday
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """


def to_date_id(day):
    """Return the id of a date: YYYYMMDD as an integer.

    Args:
        day: Date.
    """
    return int(day.strftime('%Y%m%d'))


def to_quarter(day):
    """Return the quarter of a date (1-4).

    Args:
        day: Date.
    """
    return (day.month - 1) // 3 + 1


def is_weekend(day):
    """Tell whether a date is Saturday or Sunday.

    Args:
        day: Date.
    """
    return day.weekday() >= FIRST_WEEKEND_DAY


def is_weekday(day):
    """Tell whether a date is Monday to Friday.

    Args:
        day: Date.
    """
    return day.weekday() < FIRST_WEEKEND_DAY


def build_date_record(day, season_name):
    """Return the dim_date record of one date.

    Args:
        day: Date.
        season_name: Name of the season, e.g. 2020/21; None between seasons.
    """
    return (
        to_date_id(day), day, day.year, to_quarter(day), day.month, day.day,
        day.weekday(), DAY_NAMES[day.weekday()], MONTH_NAMES[day.month - 1], season_name,
        int(is_weekend(day)), int(is_weekday(day))
    )


def load_dim_date(connection, cursor, matches, date_to_season):
    """STEP 9: Load dim_date.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        matches: Matches.
        date_to_season: Map of dates to season names.
    """
    print('9. Loading dim_date...')
    days = each_day(*match_date_range(matches))
    records = [build_date_record(day, date_to_season.get(day)) for day in days]
    insert_in_batches(connection, cursor, INSERT_SQL, records, BATCH_SIZE)
    print(f'   Loaded {len(records)} dates.')
    return fetch_id_map(cursor, "SELECT dt.date_id, dt.full_date FROM dim_date AS dt")
