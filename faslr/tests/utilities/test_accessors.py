"""Check triangle measure selection with and without a line of business."""

import numpy as np
import pytest

# Chainladder 0.10.1 leaves its sample loader's variadic arguments untyped.
from chainladder.utils.utility_functions import load_sample as load_chainladder_sample  # pyright: ignore[reportUnknownVariableType]

from faslr.utilities.accessors import get_column
from faslr.utilities.sample import load_sample


def test_get_column() -> None:
    """Keep all other liability insurers and their individual incurred losses."""
    triangle = load_chainladder_sample("clrd")
    selected = get_column(triangle, "IncurLoss", lob="othliab")

    assert list(selected.columns) == ["IncurLoss"]
    assert len(selected.index) == 236
    assert set(selected.index["LOB"]) == {"othliab"}

    # First-year incurred losses for accident year 1988 in clrd.csv.
    incurred = np.asarray(selected.values, dtype=np.float64)
    insurers = list(selected.index["GRNAME"])
    assert incurred[insurers.index("California Cas Grp"), 0, 0, 0] == 445
    assert incurred[insurers.index("Buckeye Ins Grp"), 0, 0, 0] == 61

    with pytest.raises(ValueError, match="Unknown line of business 'missing'"):
        get_column(triangle, "IncurLoss", lob="missing")
    with pytest.raises(ValueError, match="Unknown triangle measure 'LOB'"):
        get_column(triangle, "LOB", lob="othliab")


def test_get_column_no_lob() -> None:
    """Retain all rows without requiring a line of business index."""
    triangle = load_chainladder_sample("clrd")
    selected = get_column(triangle, "CumPaidLoss", lob=None)

    assert list(selected.columns) == ["CumPaidLoss"]
    assert selected.index.equals(triangle.index)
    paid = np.asarray(selected.values, dtype=np.float64)
    original = np.asarray(triangle.values, dtype=np.float64)
    paid_column = list(map(str, triangle.columns)).index("CumPaidLoss")
    np.testing.assert_array_equal(paid[:, 0], original[:, paid_column])

    xyz = load_sample("xyz")
    selected = get_column(xyz, "Paid Claims", lob=None)
    amounts = np.asarray(selected.values, dtype=np.float64)
    assert amounts.shape == (1, 1, 11, 11)
    assert np.isnan(amounts[0, 0, 0, 0])
    assert amounts[0, 0, 1, 9] == 24_817

    with pytest.raises(ValueError, match="requires a 'LOB' index column"):
        get_column(xyz, "Paid Claims", lob="othliab")
    with pytest.raises(ValueError, match="Unknown triangle measure 'missing'"):
        get_column(xyz, "missing", lob=None)
