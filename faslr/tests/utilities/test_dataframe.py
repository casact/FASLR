"""Check the initial exclusion mask for a claims triangle."""

import pandas as pd

from faslr.utilities import df_set_false


def test_df_set_false() -> None:
    """Preserve triangle labels and leave all cells unexcluded, even missing ones."""
    claims = pd.DataFrame(
        {
            12: [
                500,
                0,
            ],
            24: [
                750,
                None,
            ],
        },
        index=[
            2023,
            2024,
        ],
        dtype="Int64",
    )
    claims.index.name = "Accident Year"
    claims.columns.name = "Development Month"
    original = claims.copy()

    mask = df_set_false(claims)

    assert mask.index.identical(original.index)
    assert mask.columns.identical(original.columns)
    assert mask.dtypes.eq("bool").all()
    assert not mask.to_numpy().any()
    mask.loc[2023, 12] = True
    pd.testing.assert_frame_equal(claims, original)


def test_df_set_false_empty() -> None:
    """Retain development columns and Boolean types when no years are present."""
    claims = pd.DataFrame(columns=[12])
    mask = df_set_false(claims)

    assert mask.shape == (0, 1)
    assert mask.columns.identical(claims.columns)
    assert mask.dtypes[12] == "bool"
