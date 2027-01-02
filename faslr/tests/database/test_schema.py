"""Check the representations of the current database models."""

from faslr.database.schema import (
    IndexTable,
    IndexValuesTable,
    ProjectTable,
    ProjectViewData,
    ProjectViewTable,
    UserTable,
)


def test_project_table() -> None:

    project_table = ProjectTable()

    repr(project_table)


def test_user_table() -> None:

    user_table = UserTable()

    repr(user_table)


def test_project_view_table() -> None:

    project_view_table = ProjectViewTable()

    repr(project_view_table)


def test_project_view_data() -> None:

    project_view_data = ProjectViewData()

    repr(project_view_data)


def test_index_table() -> None:

    index_table = IndexTable()

    repr(index_table)


def test_index_values_table() -> None:

    index_values_table = IndexValuesTable()

    repr(index_values_table)
