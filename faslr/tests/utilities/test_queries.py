from faslr.hierarchy import ProjectStore
from faslr.utilities.queries import segment_views


def test_segment_views(sample_db):
    """A new segment cannot see the sample's Auto view.

    :param sample_db: Path to an isolated copy of the sample SQLite database.
    :type sample_db: str
    :rtype: None
    """
    store = ProjectStore(sample_db)
    _, segments = store.contents()
    key = store.save("segment", "New")
    with store.engine.connect() as connection:
        assert connection.execute(segment_views(key)).all() == []
        assert (
            connection.execute(segment_views(segments[0].segment_id)).one().name
            == "Auto"
        )
