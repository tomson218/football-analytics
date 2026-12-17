"""
common/constants.py — Central repository for ETL, ML and statistical analysis constants.
"""
import os
from typing import NamedTuple

# ---------------------------------------------------------------------------
# Paths and database
# ---------------------------------------------------------------------------
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS_DIR = os.path.join(os.path.dirname(BACKEND_DIR), 'docs')

RAW_CSV_DIR = os.path.join(BACKEND_DIR, 'csv', 'raw')
CLEAN_CSV_DIR = os.path.join(BACKEND_DIR, 'csv', 'clean')

ML_DIR = os.path.join(BACKEND_DIR, 'ml_exploratory_analysis')
ML_DATA_DIR = os.path.join(ML_DIR, 'data')
MODELS_DIR = os.path.join(ML_DIR, 'models')
RESULTS_DIR = os.path.join(ML_DIR, 'results')
MATCHES_CSV_PATH = os.path.join(ML_DATA_DIR, 'matches_cleaned.csv')
TARGET_CSV_PATH = os.path.join(ML_DATA_DIR, 'y_binary.csv')
MODEL_COMPARISON_PATH = os.path.join(RESULTS_DIR, 'model_comparison.json')

DB_NAME = 'football_dw'
# throwaway database of the integration tests, the test-db service of docker-compose.yaml
TEST_DB_NAME = 'football_dw_test'
TEST_DB_PORT = 3308
RAW_TABLES = ['raw_eloRatings', 'raw_Matches']
DIMENSION_TABLES = ['dim_country', 'dim_division', 'dim_team', 'dim_season', 'dim_date']
FACT_TABLES = ['fact_matches']

# ---------------------------------------------------------------------------
# Domain values (shared by the code and the CHECK constraints in database/tables/)
# ---------------------------------------------------------------------------
HOME_WIN, DRAW, AWAY_WIN = 'H', 'D', 'A'
MATCH_RESULTS = [HOME_WIN, DRAW, AWAY_WIN]
RESULT_CODES = {HOME_WIN: 1, DRAW: 0, AWAY_WIN: -1}

# Countries of the clubs in the Elo ratings (includes every league country)
COUNTRY_CODES = [
    'AUT', 'BEL', 'DEN', 'ENG', 'ESP', 'FIN', 'FRA', 'GER', 'GRE', 'ITA',
    'NED', 'NOR', 'POL', 'POR', 'ROM', 'RUS', 'SCO', 'SWE', 'TUR'
]
DEFAULT_COUNTRY = 'GER'

CURRENT_RECORD, HISTORICAL_RECORD = 'current', 'historical'
RECORD_TYPES = [CURRENT_RECORD, HISTORICAL_RECORD]

MIN_QUARTER, MAX_QUARTER = 1, 4
MIN_MONTH, MAX_MONTH = 1, 12
MIN_DAY_OF_MONTH, MAX_DAY_OF_MONTH = 1, 31
MIN_DAY_OF_WEEK, MAX_DAY_OF_WEEK = 0, 6  # 0=Mon, 6=Sun
FIRST_WEEKEND_DAY = 5
BOOLEANS = [0, 1]

# Range of points from the last 3 and 5 matches
MIN_FORM_POINTS = 0
MAX_FORM3_POINTS = 9
MAX_FORM5_POINTS = 15

# ---------------------------------------------------------------------------
# ML feature columns (CatBoost HomeNoLose models)
# ---------------------------------------------------------------------------

# All 25 numerical features from matches_cleaned.csv (base model)
FEATURE_COLUMNS_BASE = [
    'C_LTA', 'HomeElo', 'AwayElo',
    'Form3Home', 'Form5Home', 'Form3Away', 'Form5Away',
    'OddDraw', 'OddAway', 'OddHome',
    'MaxHome', 'MaxDraw', 'MaxAway',
    'Over25', 'Under25', 'MaxOver25', 'MaxUnder25',
    'HandiSize', 'HandiHome', 'HandiAway',
    'C_LTH', 'C_VHD', 'C_VAD', 'C_PHB', 'C_HTB'
]

# 10-feature model (top features by importance from base model)
FEATURE_COLUMNS_10 = [
    'OddHome', 'MaxAway', 'MaxHome',
    'OddAway', 'OddDraw', 'MaxDraw',
    'HandiSize', 'HandiHome',
    'C_HTB', 'C_LTA'
]

# 6-feature model (top 6 features by importance from base model)
FEATURE_COLUMNS_6 = [
    'OddHome', 'OddAway', 'MaxAway',
    'HandiSize', 'MaxHome', 'MaxDraw'
]

# ---------------------------------------------------------------------------
# ML training and evaluation
# ---------------------------------------------------------------------------
RANDOM_STATE = 42
TEST_SIZE = 0.1
VALIDATION_SIZE = 1 / 9  # of the data left after the test split
CLASSIFICATION_THRESHOLD = 0.5

PARAM_GRID = {
    'iterations': [100, 300, 500],
    'depth': [4, 5, 6],
    'learning_rate': [0.03, 0.05, 0.1],
    'l2_leaf_reg': [1, 3, 5],
    'border_count': [64, 128],
}
VALIDATION_METRICS = ['AUC', 'Accuracy', 'Precision', 'Recall', 'Logloss']
CLASS_LABELS = ['Away Win (A)', 'Home No Lose (H/D)']
SAMPLE_SIZE = 20

# ---------------------------------------------------------------------------
# ETL configuration
# ---------------------------------------------------------------------------

# Top leagues to filter
TOP_LEAGUES = ['I1', 'SP1', 'D1', 'F1', 'N1']

# Date range
START_DATE = '2020-08-01'
END_DATE = '2025-06-30'

# Division to country mapping
DIVISION_TO_COUNTRY = {
    'I1': 'ITA',
    'SP1': 'ESP',
    'D1': 'GER',
    'F1': 'FRA',
    'N1': 'NED'
}

# League display names
LEAGUE_NAMES = {
    'I1': 'Serie A',
    'SP1': 'La Liga',
    'D1': 'Bundesliga',
    'F1': 'Ligue 1',
    'N1': 'Eredivisie'
}

# Batch insert size
BATCH_SIZE = 1000

# Day and month names (for dim_date)
DAY_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

MONTH_NAMES = [
    'January', 'February', 'March', 'April', 'May', 'June',
    'July', 'August', 'September', 'October', 'November', 'December'
]

# Columns a match must have to be loaded
REQUIRED_COLUMNS = ['FTHome', 'FTAway', 'FTResult', 'HTHome', 'HTAway', 'HTResult', 'HomeTeam', 'AwayTeam']

# Numeric columns in raw_Matches
NUMERIC_COLUMNS = [
    'HomeElo', 'AwayElo',
    'Form3Home', 'Form5Home', 'Form3Away', 'Form5Away',
    'FTHome', 'FTAway', 'HTHome', 'HTAway',
    'HomeShots', 'AwayShots', 'HomeTarget', 'AwayTarget',
    'HomeFouls', 'AwayFouls', 'HomeCorners', 'AwayCorners',
    'HomeYellow', 'AwayYellow', 'HomeRed', 'AwayRed',
    'OddHome', 'OddDraw', 'OddAway',
    'MaxHome', 'MaxDraw', 'MaxAway',
    'Over25', 'Under25', 'MaxOver25', 'MaxUnder25',
    'HandiSize', 'HandiHome', 'HandiAway',
    'C_LTH', 'C_LTA', 'C_VHD', 'C_VAD', 'C_HTB', 'C_PHB'
]

# Form and goal columns (int)
FORM_COLUMNS = ['Form3Home', 'Form3Away', 'Form5Home', 'Form5Away']
GOAL_COLUMNS = ['FTHome', 'FTAway', 'HTHome', 'HTAway']

# Match statistics columns (int)
MATCH_STATS_COLUMNS = [
    'HomeShots', 'AwayShots', 'HomeTarget', 'AwayTarget',
    'HomeFouls', 'AwayFouls', 'HomeCorners', 'AwayCorners',
    'HomeYellow', 'AwayYellow', 'HomeRed', 'AwayRed'
]

# Odds columns (all 10)
ODDS_COLUMNS = [
    'OddHome', 'OddDraw', 'OddAway',
    'MaxHome', 'MaxDraw', 'MaxAway',
    'Over25', 'Under25', 'MaxOver25', 'MaxUnder25'
]

# Average and maximum 1X2 odds columns (used for odds distribution)
ODDS_1X2_COLUMNS = ['OddHome', 'OddDraw', 'OddAway', 'MaxHome', 'MaxDraw', 'MaxAway']

# Average odds columns (3 — used for implied probability)
AVG_ODDS_COLUMNS = ['OddHome', 'OddDraw', 'OddAway']

# Probability columns
PROB_COLUMNS = ['C_LTH', 'C_LTA', 'C_VHD', 'C_VAD', 'C_HTB', 'C_PHB']

# raw_Matches columns for INSERT
RAW_MATCHES_COLUMNS = [
    'id', 'Division', 'MatchDate', 'MatchTime', 'HomeTeam', 'AwayTeam',
    'HomeElo', 'AwayElo', 'Form3Home', 'Form5Home', 'Form3Away', 'Form5Away',
    'FTHome', 'FTAway', 'FTResult', 'HTHome', 'HTAway', 'HTResult',
    'HomeShots', 'AwayShots', 'HomeTarget', 'AwayTarget',
    'HomeFouls', 'AwayFouls', 'HomeCorners', 'AwayCorners',
    'HomeYellow', 'AwayYellow', 'HomeRed', 'AwayRed',
    'OddHome', 'OddDraw', 'OddAway',
    'MaxHome', 'MaxDraw', 'MaxAway',
    'Over25', 'Under25', 'MaxOver25', 'MaxUnder25',
    'HandiSize', 'HandiHome', 'HandiAway',
    'C_LTH', 'C_LTA', 'C_VHD', 'C_VAD', 'C_HTB', 'C_PHB'
]

# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------
LEAGUE_COLORS = ['#9467bd', '#1f77b4', '#2ca02c', '#d62728', '#ff7f0e']


class CardColors(NamedTuple):
    """Colors of a card type in the charts."""
    fill: str
    edge: str


class CardBar(NamedTuple):
    """One bar of the cards chart."""
    column: str
    label: str
    colors: CardColors


YELLOW_CARD = CardColors(fill='#ffcc00', edge='#cc9900')
RED_CARD = CardColors(fill='#ff3333', edge='#cc0000')

CARD_BARS = [
    CardBar('HomeYellow', 'Yellow (home)', YELLOW_CARD),
    CardBar('AwayYellow', 'Yellow (away)', YELLOW_CARD),
    CardBar('HomeRed', 'Red (home)', RED_CARD),
    CardBar('AwayRed', 'Red (away)', RED_CARD),
]

CLUB_COLORS = {
    'Real Madrid': '#1f77b4',
    'Ajax': '#ff7f0e',
    'Bayern Munich': '#2ca02c',
    'Inter': '#d62728',
    'Paris SG': '#9467bd',
}

# Side, shots on target column, goals column and point color
SCATTER_SIDES = [
    ('home', 'HomeTarget', 'FTHome', 'blue'),
    ('away', 'AwayTarget', 'FTAway', 'green'),
]

# Training curves
TRAIN_COLOR, VALIDATION_COLOR = '#2a78d6', '#eb6834'
BACKGROUND_COLOR, TEXT_COLOR, LABEL_COLOR, MUTED_TEXT_COLOR = '#fcfcfb', '#0b0b0b', '#52514e', '#898781'
GRID_COLOR, AXIS_COLOR = '#e1e0d9', '#c3c2b7'
