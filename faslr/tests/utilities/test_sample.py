"""Check bundled triangle selection and errors for invalid sample keys."""

import numpy as np
import pytest

from faslr.utilities.sample import (
    load_sample,
    samples,
)


def test_us_industry_auto() -> None:
    """Check paid and reported industry losses at both ends of the triangle."""
    triangle = load_sample("us_industry_auto")

    assert triangle.is_cumulative
    values = np.asarray(triangle.values, dtype=np.float64)
    assert values.shape == (1, 2, 10, 10)
    assert list(triangle.columns) == [
        "Paid Claims",
        "Reported Claims",
    ]
    assert list(triangle.origin.year) == list(range(1998, 2008))
    assert list(triangle.development) == list(range(12, 121, 12))

    # Each successive accident year has one fewer observed development period.
    paid, reported = values[0]
    observed = np.tri(10, dtype=bool)[::-1]
    np.testing.assert_array_equal(np.isnan(paid), ~observed)
    np.testing.assert_array_equal(np.isnan(reported), ~observed)
    assert (paid[0, 0], reported[0, 0]) == (18_539_254, 37_017_487)
    assert (paid[0, -1], reported[0, -1]) == (47_644_187, 47_742_304)
    assert (paid[-1, 0], reported[-1, 0]) == (27_229_969, 48_853_563)


def test_xyz() -> None:
    """Preserve missing early valuations and the observed XYZ claim amounts."""
    triangle = load_sample("xyz")

    assert triangle.is_cumulative
    values = np.asarray(triangle.values, dtype=np.float64)
    assert values.shape == (1, 2, 11, 11)
    assert list(triangle.columns) == [
        "Paid Claims",
        "Reported Claims",
    ]
    assert list(triangle.origin.year) == list(range(1998, 2009))
    assert list(triangle.development) == list(range(12, 133, 12))

    # The CSV leaves both measures blank for calendar years 1998 and 1999.
    paid, reported = values[0]
    observed = np.tri(11, dtype=bool)[::-1]
    observed[0, :2] = False
    observed[1, 0] = False
    np.testing.assert_array_equal(np.isnan(paid), ~observed)
    np.testing.assert_array_equal(np.isnan(reported), ~observed)
    assert (paid[0, 2], reported[0, 2]) == (6_309, 11_171)
    assert (paid[1, 9], reported[1, 9]) == (24_817, 25_107)
    assert (paid[-1, 0], reported[-1, 0]) == (3_409, 18_632)


def test_mack97() -> None:
    """Check the Mack sample's single cumulative case incurred measure."""
    triangle = load_sample("mack97")

    assert triangle.is_cumulative
    values = np.asarray(triangle.values, dtype=np.float64)
    assert values.shape == (1, 1, 10, 10)
    assert list(triangle.columns) == ["Case Incurred"]
    assert list(triangle.origin.year) == list(range(1991, 2001))
    assert list(triangle.development) == list(range(12, 121, 12))

    incurred = values[0, 0]
    observed = np.tri(10, dtype=bool)[::-1]
    np.testing.assert_array_equal(np.isnan(incurred), ~observed)
    assert incurred[0, 0] == 5_012
    assert incurred[0, -1] == 18_834
    assert incurred[-1, 0] == 2_063


@pytest.mark.parametrize(
    "name",
    [
        "blah",
        "XYZ",
        "",
    ],
)
def test_invalid_sample(name: str) -> None:
    """
    Verify that invalid keys identify the rejected input and suggest valid keys.

    Parameters
    ----------
    name : str
        Unknown, incorrectly capitalized or empty sample key.
    """
    with pytest.raises(ValueError) as error:
        load_sample(name)

    message = str(error.value)
    assert f"Unknown sample {name!r}" in message
    assert "xyz" in message
    assert "mack97" in message


def test_missing_sample_file(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Distinguish a missing CSV from an unknown sample key.

    Parameters
    ----------
    monkeypatch : pytest.MonkeyPatch
        Temporarily points a known key to a missing file.
    """
    monkeypatch.setitem(samples, "xyz", "missing-xyz.csv")
    with pytest.raises(FileNotFoundError) as error:
        load_sample("xyz")
    assert str(error.value.filename).endswith("missing-xyz.csv")
