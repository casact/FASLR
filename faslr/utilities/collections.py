def subset_dict(input_dict: dict, keys: list) -> dict:
    """
    Select dictionary entries by key.

    Parameters
    ----------
    input_dict : dict
        Dictionary to select entries from.
    keys : list
        Keys to retain, in the desired order.

    Returns
    -------
    dict
        Entries corresponding to the requested keys.

    Raises
    ------
    KeyError
        If a requested key is missing from the dictionary.
    """
    idx_dict = {k: input_dict[k] for k in keys}

    return idx_dict
