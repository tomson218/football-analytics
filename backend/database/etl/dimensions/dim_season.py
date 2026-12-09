"""
dim_season.py — Load dim_season and map every day of a season to the season name.
A season goes from 1 August to 30 June.
"""
from datetime import date
from id_map import fetch_id_map
from match_dates import each_day, match_date_range

INSERT_SQL = """
            INSERT INTO dim_season (season_name, start_year, end_year, start_date, end_date)
            VALUES (%s, %s, %s, %s, %s)
        """


def first_season_year(first_date):
    """Start year of the season of the first match. A match played until June belongs to the season that started a year before."""
    if first_date.month <= 6:
        return first_date.year - 1
    return first_date.year


def build_season(year):
    """Return the season that starts in the given year, e.g. 2020 -> 2020/21."""
    return {
        'name': f"{year}/{str(year + 1)[-2:]}",
        'start_year': year,
        'end_year': year + 1,
        'start_date': date(year, 8, 1),
        'end_date': date(year + 1, 6, 30),
    }


def generate_seasons(first_date, last_date):
    """Return all seasons between the first and the last match."""
    return [build_season(year) for year in range(first_season_year(first_date), last_date.year + 1)]


def map_dates_to_seasons(seasons):
    """Map every day of every season to the season name (days in July have no season)."""
    date_to_season = {}
    for season in seasons:
        for day in each_day(season['start_date'], season['end_date']):
            date_to_season[day] = season['name']
    return date_to_season


def load_dim_season(connection, cursor, matches):
    """STEP 8: Load dim_season. Returns season name -> season_id and date -> season name."""
    print('8. Loading dim_season...')
    seasons = generate_seasons(*match_date_range(matches))

    for season in seasons:
        cursor.execute(INSERT_SQL, (
            season['name'], season['start_year'], season['end_year'], season['start_date'], season['end_date'],
        ))
    connection.commit()
    print(f'   Loaded {len(seasons)} seasons.')

    season_name_to_id = fetch_id_map(cursor, "SELECT s.season_id, s.season_name FROM dim_season AS s")
    return season_name_to_id, map_dates_to_seasons(seasons)
