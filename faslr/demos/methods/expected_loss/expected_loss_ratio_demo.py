"""
Boilerplate code for writing demos.
"""

import sys

import pandas as pd
from PyQt6.QtWidgets import QApplication

from faslr.demos.sample_db import set_sample_db
from faslr.index import FIndex
from faslr.methods.expected_loss import ExpectedLossRatioWidget

set_sample_db()

origin = [
    1998,
    1999,
    2000,
    2001,
    2002,
    2003,
    2004,
    2005,
    2006,
    2007,
    2008,
]

ult_claims = [
    15901,
    25123,
    37435,
    39543,
    48953,
    47404,
    77662,
    78497,
    65239,
    62960,
    61262,
]

earned_premium = [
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

prem_trend = FIndex(from_id=1)
loss_trend = FIndex(from_id=2)
tort_reform = FIndex(from_id=3)

averages = pd.DataFrame(
    data=[
        [
            True,
            "7-year Straight",
            "Straight",
            "7",
        ],
        [
            False,
            "7-year Excl. High/Low",
            "Medial",
            "7",
        ],
        [
            False,
            "3-year Straight",
            "Straight",
            "3",
        ],
        [
            False,
            "5-year Straight",
            "Straight",
            "5",
        ],
    ],
    columns=[
        "Selected",
        "Label",
        "Type",
        "Number of Years",
    ],
)


app = QApplication(sys.argv)

expected_loss_ratio_widget = ExpectedLossRatioWidget(
    origin=origin,
    # premium_indexes=[prem_trend],
    # claim_indexes=[loss_trend, tort_reform],
    premium=earned_premium,
    claims=ult_claims,
    averages=averages,
)


expected_loss_ratio_widget.show()

app.exec()
