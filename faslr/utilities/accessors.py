"""Select measures and lines of business from claims triangles."""

from chainladder.core.triangle import Triangle


def get_column(
    triangle: Triangle,
    column: str,
    lob: str | None,
) -> Triangle:
    """
    Select one measure, optionally filtering by line of business.

    Parameters
    ----------
    triangle : Triangle
        Source triangle with one or more measures.
    column : str
        Exact measure name from ``triangle.columns``, such as ``"IncurLoss"``.
    lob : str or None
        Exact value in the ``LOB`` index column. Pass ``None`` to keep all
        rows, including when the triangle has no ``LOB`` index column.

    Returns
    -------
    Triangle
        Single-measure triangle retaining each matching row separately.

    Raises
    ------
    ValueError
        If the measure is unknown, or if filtering requires a missing
        ``LOB`` index column or matches no rows.
    """
    if column not in triangle.columns:
        raise ValueError(f"Unknown triangle measure {column!r}.")

    if lob is not None:
        if "LOB" not in triangle.index.columns:
            raise ValueError(
                "Filtering by line of business requires a 'LOB' index column."
            )
        matches = triangle.index["LOB"] == lob
        if not matches.any():
            raise ValueError(f"Unknown line of business {lob!r}.")
        triangle = triangle[matches]

    return triangle[[column]]
