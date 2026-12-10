"""
pearson_corr.py — Pearson correlation between the half-time and the full-time result.
Results are coded as H=1, D=0, A=-1.
"""
import pandas as pd
from scipy.stats import pearsonr
from common.constants import RESULT_CODES


def encode_results(results):
    """H -> 1, D -> 0, A -> -1"""
    return [RESULT_CODES[result] for result in results]


def pearson_correlation(matches: pd.DataFrame):
    """Return the correlation coefficient and the p-value of HTResult vs FTResult."""
    return pearsonr(encode_results(matches["HTResult"]), encode_results(matches["FTResult"]))
