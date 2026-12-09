"""
dim_date.py — Load dim_date: one row for every day between the first and the last match.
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


def build_date_record(day, season_name):
    """Return the dim_date row of one day. season_name is None for days between seasons."""
    date_id = int(day.strftime('%Y%m%d'))  # e.g. 20200815
    quarter = (day.month - 1) // 3 + 1
    weekday = day.weekday()  # 0 = Monday, 6 = Sunday
    is_weekend = 1 if weekday >= FIRST_WEEKEND_DAY else 0

    return (
        date_id, day, day.year, quarter, day.month, day.day,
        weekday, DAY_NAMES[weekday], MONTH_NAMES[day.month - 1], season_name,
        is_weekend, 1 - is_weekend,
    )


def load_dim_date(connection, cursor, matches, date_to_season):
    """STEP 9: Load dim_date and return a map date -> date_id."""
    print('9. Loading dim_date...')
    first_day, last_day = match_date_range(matches)
    records = [build_date_record(day, date_to_season.get(day)) for day in each_day(first_day, last_day)]
    insert_in_batches(connection, cursor, INSERT_SQL, records, BATCH_SIZE)
    print(f'   Loaded {len(records)} dates.')
    return fetch_id_map(cursor, "SELECT dt.date_id, dt.full_date FROM dim_date AS dt")
