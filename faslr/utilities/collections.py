"""Select dictionary entries for index metadata and calculations."""

from collections.abc import (
    Iterable,
    Mapping,
)


def subset_dict[K, V](
    input_dict: Mapping[K, V],
    keys: Iterable[K],
) -> dict[K, V]:
    """
    Select entries in the order their keys are requested.

    Parameters
    ----------
    input_dict : Mapping
        Source of the values to select.
    keys : iterable
        Keys to include. Repeated keys retain their first position.

    Returns
    -------
    dict
        New dictionary referencing the original values. An empty selection
        returns an empty dictionary.

    Raises
    ------
    KeyError
        If the source mapping cannot provide a requested key.
    """
    return {key: input_dict[key] for key in keys}
