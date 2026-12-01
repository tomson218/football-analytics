"""
pearson_corr.py — Pearson correlation between HT and FT result.
Encoding: H=1, D=0, A=-1.
"""
import pandas as pd
from scipy.stats import pearsonr
from common.constants import RESULT_CODES


def encode_results(results):
    """Convert match results to numbers: H=1, D=0, A=-1.

    Args:
        results: Match results (H, D, A).
    """
    return [RESULT_CODES[result] for result in results]


def pearson_correlation(df: pd.DataFrame):
    """
    Calculates Pearson correlation coefficient between half-time result
    (HTResult) and full-time result (FTResult).
    Encoding: H=1, D=0, A=-1.

    Args:
        df: Matches.
    """
    r, p_value = pearsonr(encode_results(df["HTResult"]), encode_results(df["FTResult"]))
    return r, p_value
