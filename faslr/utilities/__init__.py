"""Expose shared FASLR utilities and configure new SQLite connections."""

import sqlite3

from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlalchemy.pool import ConnectionPoolEntry

from faslr.utilities.chainladder import (
    fetch_cdf,
    fetch_latest_diagonal,
    fetch_origin,
    fetch_ultimate,
    table_from_tri,
)
from faslr.utilities.collections import subset_dict
from faslr.utilities.dataframe import df_set_false
from faslr.utilities.gui import open_item_tab
from faslr.utilities.sample import (
    auto_bi_olep,
    load_sample,
    ppa_loss_trend,
    ppa_premium_trend,
    tort_index,
)


@event.listens_for(Engine, "connect")
def set_sqlite_pragma(
    dbapi_connection: object,
    connection_record: ConnectionPoolEntry,
) -> None:
    """
    Enable foreign key checks when SQLAlchemy opens a SQLite connection.

    Parameters
    ----------
    dbapi_connection : object
        Newly opened driver connection. Other database drivers are ignored.
    connection_record : ConnectionPoolEntry
        Pool entry supplied by SQLAlchemy for the connection event.

    Raises
    ------
    sqlite3.Error
        If SQLite cannot execute the pragma.
    """
    if not isinstance(dbapi_connection, sqlite3.Connection):
        return

    # SQLite ignores foreign_keys inside a transaction, including the one
    # opened automatically on connect when autocommit is disabled.
    previous = dbapi_connection.autocommit
    try:
        dbapi_connection.autocommit = True
        dbapi_connection.execute("PRAGMA foreign_keys=ON").close()
    finally:
        dbapi_connection.autocommit = previous
