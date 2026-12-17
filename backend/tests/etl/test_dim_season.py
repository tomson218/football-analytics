"""
test_dim_season.py — Tests of the dim season (etl).
"""
from datetime import date
import pytest
from dim_season import build_season, season_start_year, generate_seasons, map_dates_to_seasons


@pytest.mark.parametrize(('day', 'expected'), [
    (date(2021, 6, 30), 2020),
    (date(2021, 7, 1), 2021),
    (date(2020, 8, 1), 2020),
    (date(2021, 1, 1), 2020),
])
def test_season_start_year(day, expected):
    result = season_start_year(day)

    assert result == expected


@pytest.mark.parametrize(('year', 'expected'), [(2020, '2020/21'), (1999, '1999/00'), (2008, '2008/09')])
def test_season_name(year, expected):
    result = build_season(year)['name']

    assert result == expected


def test_season_lasts_from_august_to_june():
    season = build_season(2023)

    result = (
        (season['start_year'], season['end_year']),
        (season['start_date'], season['end_date']),
    )
    expected = (
        (2023, 2024),
        (date(2023, 8, 1), date(2024, 6, 30)),
    )

    assert result == expected


def test_generate_seasons_covers_every_year():
    seasons = generate_seasons(date(2020, 9, 1), date(2022, 12, 1))

    result = [season['name'] for season in seasons]
    expected = ['2020/21', '2021/22', '2022/23']

    assert result == expected


def test_generate_seasons_ends_with_the_season_of_the_last_match():
    seasons = generate_seasons(date(2020, 8, 1), date(2022, 1, 15))

    result = [season['name'] for season in seasons]
    expected = ['2020/21', '2021/22']

    assert result == expected


def test_map_dates_to_seasons_leaves_july_without_a_season():
    date_to_season = map_dates_to_seasons([build_season(2020), build_season(2021)])

    result = (
        date_to_season[date(2020, 8, 1)],
        date_to_season[date(2021, 6, 30)],
        date_to_season[date(2021, 8, 1)],
        date(2021, 7, 15) in date_to_season,
    )
    expected = (
        '2020/21',
        '2020/21',
        '2021/22',
        False,
    )

    assert result == expected
