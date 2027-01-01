"""Check bundled triangle selection and errors for invalid sample keys."""

import pytest

from faslr.utilities.sample import (
    load_sample,
    samples,
)


def test_us_industry_auto():
    load_sample("us_industry_auto")


def test_xyz():
    load_sample("xyz")


def test_mack97():
    load_sample("mack97")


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
