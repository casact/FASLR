import os

import chainladder as cl
import pandas as pd
from chainladder import Triangle

from faslr.samples.xyz_expected_loss import (
    XYZ_RATE_CHANGES as XYZ_RATE_CHANGES,
    XYZ_RATE_INDEX as XYZ_RATE_INDEX,
    XYZ_SAMPLE_YEARS as XYZ_SAMPLE_YEARS,
    XYZ_TORT_CHANGES as XYZ_TORT_CHANGES,
    XYZ_TORT_INDEX as XYZ_TORT_INDEX,
    XYZ_TREND_INDEX as XYZ_TREND_INDEX,
)

samples = {
    "mack97": "mack_1997.csv",
    "us_industry_auto": "friedland_us_industry_auto.csv",
    "uspp_incr_case": "friedland_uspp_auto_increasing_case.csv",
    "xyz": "friedland_xyz_auto_bi.csv",
    "us_auto_steady_state": "friedland_us_auto_steady_state.csv",
    "auto_bi": "friedland_auto_bi_insurer.csv",
    "uspp_auto_incr_claim": "friedland_uspp_auto_increasing_claim.csv",
}

auto_bi_olep = [
    20000,
    31500,
    45000,
    50000,
    61183,
    69175,
    99322,
    138151,
    107578,
    62438,
    47797,
]

tort_index = {
    "Name": ["Tort Reform"],
    "Description": ["Adjustments for private passenger law reforms."],
    "Origin": [
        2000,
        2001,
        2002,
        2003,
        2004,
        2005,
        2006,
        2007,
        2008,
    ],
    "Change": [
        0,
        0,
        0,
        0,
        -(1 - 0.67 / 0.75),
        -0.25,
        0,
        0,
        0,
    ],
}

ppa_loss_trend = {
    "Name": ["PPA Loss Trend"],
    "Description": ["14.5% trend for private passenger auto liability claims."],
    "Origin": [
        2000,
        2001,
        2002,
        2003,
        2004,
        2005,
        2006,
        2007,
        2008,
    ],
    "Change": [0.145 for x in range(9)],
}

ppa_premium_trend = {
    "Name": ["PPA Premium Trend"],
    "Description": ["5% premium trend for private passenger auto liability"],
    "Origin": [
        2000,
        2001,
        2002,
        2003,
        2004,
        2005,
        2006,
        2007,
        2008,
    ],
    "Change": [0.05 for x in range(9)],
}


def load_sample(sample_name: str) -> Triangle:
    """
    Load a bundled claims dataset as a cumulative triangle.

    Parameters
    ----------
    sample_name : str
        Dataset key from the module's ``samples`` dictionary, such as
        ``"xyz"``, ``"us_industry_auto"`` or ``"mack97"``.

    Returns
    -------
    Triangle
        Paid and reported claims by accident year and calendar year.
        The Mack sample contains case incurred losses instead.

    Raises
    ------
    Exception
        If the dataset key is unknown.
    """

    path = os.path.dirname(os.path.abspath(__file__))

    def join_path(fname: str):
        """
        Locate a CSV file in the bundled samples directory.

        Parameters
        ----------
        fname : str
            CSV filename associated with the sample key.

        Returns
        -------
        str
            Path to the bundled CSV file.
        """
        joined = os.path.join(path, "..", "samples", fname)
        return joined

    try:
        df_csv = pd.read_csv(join_path(samples[sample_name]))
    except KeyError:
        raise Exception("Invalid sample name.")

    if sample_name != "mack97":
        triangle = cl.Triangle(
            data=df_csv,
            origin="Accident Year",
            development="Calendar Year",
            columns=[
                "Paid Claims",
                "Reported Claims",
            ],
            cumulative=True,
        )
    else:
        triangle = cl.Triangle(
            data=df_csv,
            origin="Accident Year",
            development="Calendar Year",
            columns=["Case Incurred"],
            cumulative=True,
        )

    return triangle
