from faslr.project.manager import ProjectManager
from faslr.project.queries import segment_views


def test_segment_views(sample_db: str) -> None:
    """
    A new segment cannot see the sample's Auto view.

    Parameters
    ----------
    sample_db : str
        Path to an isolated copy of the sample SQLite database.
    """
    manager = ProjectManager(sample_db)
    _, segments = manager.contents()
    key = manager.save("segment", "New")
    with manager.engine.connect() as connection:
        assert connection.execute(segment_views(key)).all() == []
        assert (
            connection.execute(segment_views(segments[0].segment_id)).one().name
            == "Auto"
        )
