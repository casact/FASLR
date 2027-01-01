"""Check dictionary selection for index metadata."""

import pytest

from faslr.utilities import subset_dict


def test_subset_dict() -> None:
    """Check key order, repeated keys, empty selections and missing keys."""
    metadata = {
        "ID": 42,
        "Name": "Premium trend",
        "Description": "Annual change",
    }
    selected = subset_dict(
        input_dict=metadata,
        keys=[
            "Name",
            "ID",
            "Name",
        ],
    )

    assert list(selected.items()) == [
        ("Name", "Premium trend"),
        ("ID", 42),
    ]
    selected["Name"] = "Revised trend"
    assert metadata["Name"] == "Premium trend"
    assert subset_dict(metadata, []) == {}

    with pytest.raises(KeyError) as error:
        subset_dict(metadata, ["Missing"])
    assert error.value.args == ("Missing",)
