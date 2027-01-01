"""Build Boolean exclusion masks for triangle and factor tables."""

from pandas import DataFrame


def df_set_false(df: DataFrame) -> DataFrame:
    """
    Create an all-False exclusion mask with the source table's axes.

    Parameters
    ----------
    df : DataFrame
        Table whose row and column labels define the mask.

    Returns
    -------
    DataFrame
        New Boolean table with the same shape, labels and axis names as
        the source. Every cell starts as False, including cells where the
        source has missing values. The source table remains unchanged.
    """
    return DataFrame(False, index=df.index.copy(), columns=df.columns.copy())
