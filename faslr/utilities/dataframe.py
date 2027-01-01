"""Contains commonly-used DataFrame-related routines."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pandas import DataFrame


def df_set_false(df: DataFrame) -> DataFrame:
    """
    Create a Boolean frame of False values with the original axes.

    Parameters
    ----------
    df : DataFrame
        Data frame whose values are reset.

    Returns
    -------
    DataFrame
        Data frame with every cell set to False.
    """
    df = df.astype(bool)
    df.loc[:] = False

    return df
