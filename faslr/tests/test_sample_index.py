"""Check sample index storage and transaction boundaries in SQLite."""

import pytest
from sqlalchemy import (
    create_engine,
    text,
)
from sqlalchemy.orm import Session

from faslr.database.schema import Base
from faslr.samples.db.index import insert_index
from faslr.samples.xyz_expected_loss import SampleIndex


def test_insert_index() -> None:
    """Verify persisted metadata, year associations and rollback of a second index."""
    index: SampleIndex = {
        "Name": ["Auto"],
        "Description": ["Rate changes"],
        "Origin": [
            2022,
            2023,
            2024,
        ],
        "Change": [
            0.0,
            0.05,
            -0.1,
        ],
    }
    engine = create_engine("sqlite://")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            insert_index(session, index, scope="Global")
            session.commit()
            insert_index(session, index, scope="Project")
            session.flush()
            session.rollback()

        with engine.connect() as connection:
            assert connection.execute(
                text('SELECT name, description, scope FROM "index"')
            ).one() == ("Auto", "Rate changes", "Global")
            rows = connection.execute(
                text(
                    'SELECT year, change FROM index_values JOIN "index" '
                    "USING (index_id) WHERE name = 'Auto' ORDER BY year"
                )
            )
            assert list(rows) == [
                (2022, 0.0),
                (2023, 0.05),
                (2024, -0.1),
            ]
    finally:
        engine.dispose()


def test_mismatched_index() -> None:
    """Reject unequal series before adding any metadata to the session."""
    index: SampleIndex = {
        "Name": ["Auto"],
        "Description": ["Missing change"],
        "Origin": [2024],
        "Change": [],
    }
    with Session() as session:
        with pytest.raises(ValueError, match="Each origin year"):
            insert_index(session, index, scope="Global")
        assert not session.new
