"""
dim_season.py — Load dim_season and generate season mappings.
"""
from datetime import date
from typing import NamedTuple
from id_map import fetch_id_map
from match_dates import each_day, match_date_range

INSERT_SQL = """
            INSERT INTO dim_season (season_name, start_year, end_year, start_date, end_date)
            VALUES (%s, %s, %s, %s, %s)
        """


class Season(NamedTuple):
    """A season in the column order of INSERT_SQL."""
    name: str
    start_year: int
    end_year: int
    start_date: date
    end_date: date


def first_season_year(first_date):
    """Return the start year of the season of the first match. A match played by June belongs to the season started a year earlier.

    Args:
        first_date: Date of the first match.
    """
    return first_date.year - 1 if first_date.month <= 6 else first_date.year


def build_season(year):
    """Return the name, years and dates of the season starting in the given year.

    Args:
        year: Start year of the season.
    """
    return Season(
        name=f"{year}/{str(year + 1)[-2:]}",
        start_year=year,
        end_year=year + 1,
        start_date=date(year, 8, 1),
        end_date=date(year + 1, 6, 30),
    )


def generate_seasons(first_date, last_date):
    """Return all seasons between two match dates.

    Args:
        first_date: Date of the first match.
        last_date: Date of the last match.
    """
    return [build_season(year) for year in range(first_season_year(first_date), last_date.year + 1)]


def insert_season(cursor, season):
    """Insert one season.

    Args:
        cursor: MySQL cursor.
        season: Season to insert.
    """
    cursor.execute(INSERT_SQL, season)


def insert_seasons(connection, cursor, seasons):
    """Insert all seasons and commit.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        seasons: Seasons returned by generate_seasons.
    """
    for season in seasons:
        insert_season(cursor, season)
    connection.commit()


def map_dates_to_seasons(seasons):
    """Map every date of every season to its season name.

    Args:
        seasons: Seasons returned by generate_seasons.
    """
    return {
        day: season.name
        for season in seasons
        for day in each_day(season.start_date, season.end_date)
    }


def load_dim_season(connection, cursor, matches):
    """STEP 8: Load dim_season.

    Args:
        connection: Open MySQL connection, used to commit.
        cursor: MySQL cursor.
        matches: Matches.
    """
    print('8. Loading dim_season...')
    seasons = generate_seasons(*match_date_range(matches))
    insert_seasons(connection, cursor, seasons)
    print(f'   Loaded {len(seasons)} seasons.')
    season_name_to_id = fetch_id_map(cursor, "SELECT s.season_id, s.season_name FROM dim_season AS s")
    return season_name_to_id, map_dates_to_seasons(seasons)
