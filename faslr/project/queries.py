"""Queries for the segment data pane."""

from datetime import datetime

from sqlalchemy import (
    Select,
    select,
)

from faslr.database.schema import ProjectViewTable


def segment_views(
    segment_id: str,
) -> Select[int, str | None, str | None, datetime | None, datetime | None]:
    """
    List only the data views owned by the specified segment.

    Parameters
    ----------
    segment_id : str
        UUID of the segment whose views to list.

    Returns
    -------
    sqlalchemy.sql.Select
        Unexecuted query for view metadata ordered by view ID.
    """
    return (
        select(
            ProjectViewTable.view_id,
            ProjectViewTable.name,
            ProjectViewTable.description,
            ProjectViewTable.created,
            ProjectViewTable.modified,
        )
        .where(ProjectViewTable.project_id == segment_id)
        .order_by(ProjectViewTable.view_id)
    )
