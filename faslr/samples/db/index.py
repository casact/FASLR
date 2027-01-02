"""Write sample index records without running the database generator."""

from typing import Literal

from sqlalchemy.orm import Session

from faslr.database.schema import (
    IndexTable,
    IndexValuesTable,
)
from faslr.samples.xyz_expected_loss import SampleIndex


def insert_index(
    session: Session,
    index: SampleIndex,
    scope: Literal["Global", "Project"],
) -> None:
    """
    Add a sample index and its annual changes to the caller's transaction.

    Parameters
    ----------
    session : Session
        SQLAlchemy session that owns the transaction. The caller commits
        or rolls back the changes.
    index : SampleIndex
        Name and description in single-element lists, origin years and
        annual changes in decimal units. For example, 0.05 represents 5%.
    scope : {"Global", "Project"}
        Scope label stored on the index record.

    Raises
    ------
    ValueError
        If the numbers of origin years and changes differ.
    KeyError
        If a required field is missing.
    IndexError
        If the name or description list is empty.
    """
    years = index["Origin"]
    changes = index["Change"]
    if len(years) != len(changes):
        raise ValueError("Each origin year must have one index change.")

    record = IndexTable(
        name=index["Name"][0],
        description=index["Description"][0],
        scope=scope,
    )
    session.add(record)
    session.flush()

    for year, change in zip(years, changes, strict=True):
        session.add(
            IndexValuesTable(index_id=record.index_id, year=year, change=change)
        )
