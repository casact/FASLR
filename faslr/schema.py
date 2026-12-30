from datetime import datetime

from sqlalchemy import (
    DDL,
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    event,
)
from sqlalchemy.orm import (
    declarative_base,
    relationship,
)

Base = declarative_base()


class FolderTable(Base):
    """An optional container. A null parent places a folder at the root."""

    __tablename__ = "folder"
    __table_args__ = (
        CheckConstraint("length(trim(name)) > 0"),
        CheckConstraint("parent_id IS NOT folder_id"),
    )
    folder_id = Column(Integer, primary_key=True)
    parent_id = Column(
        Integer, ForeignKey("folder.folder_id", ondelete="RESTRICT"), index=True
    )
    name = Column(String, nullable=False)


# Protect the tree even when a caller bypasses the folder picker.
for operation, timing in (
    ("insert", "AFTER INSERT"),
    ("move", "BEFORE UPDATE OF parent_id"),
):
    event.listen(
        FolderTable.__table__,
        "after_create",
        DDL(f"""
        CREATE TRIGGER folder_{operation} {timing} ON folder
        WHEN NEW.parent_id IS NOT NULL
        BEGIN
            WITH RECURSIVE ancestors(id) AS (
                SELECT NEW.parent_id
                UNION
                SELECT parent_id FROM folder JOIN ancestors ON folder_id = id
            )
            SELECT RAISE(ABORT, 'Folder cycle') FROM ancestors WHERE id = NEW.folder_id;
        END
        """).execute_if(dialect="sqlite"),
    )


class SegmentTable(Base):
    """Keep the existing project UUID as the owner of views and indices."""

    __tablename__ = "segment"
    __table_args__ = (CheckConstraint("length(trim(name)) > 0"),)
    segment_id = Column(String, ForeignKey("project.project_id"), primary_key=True)
    folder_id = Column(
        Integer, ForeignKey("folder.folder_id", ondelete="RESTRICT"), index=True
    )
    name = Column(String, nullable=False)


class ProjectTable(Base):
    __tablename__ = "project"

    project_id = Column(String, primary_key=True)

    user_id = Column(Integer, ForeignKey("user.user_id"))

    created_on = Column(DateTime, default=datetime.now)

    segment = relationship("SegmentTable", uselist=False)

    user = relationship("UserTable", back_populates="project")

    project_view = relationship("ProjectViewTable", back_populates="project")

    index = relationship("IndexTable", back_populates="project")

    def __repr__(self):
        return "ProjectTable(user_id='%s', created_on='%s')>" % (
            self.user_id,
            self.created_on,
        )


class UserTable(Base):
    __tablename__ = "user"

    user_id = Column(Integer, primary_key=True)

    user_name = Column(String)

    project = relationship("ProjectTable", back_populates="user")

    def __repr__(self):
        return "UserTable()>" % ()


class ProjectViewTable(Base):
    __tablename__ = "project_view"

    view_id = Column(Integer, primary_key=True)

    name = Column(String)

    description = Column(String)

    created = Column(DateTime, default=datetime.now)

    modified = Column(DateTime, default=datetime.now)

    origin = Column(String)

    development = Column(String)

    columns = Column(String)

    cumulative = Column(Boolean)

    project_id = Column(String, ForeignKey("project.project_id"))

    project = relationship("ProjectTable", back_populates="project_view")

    def __repr__(self):
        return (
            "ProjectViewsTable("
            "name='%s', "
            "description='%s', "
            "created='%s', "
            "modified='%s', "
            "project_id='%s'"
            ")>"
            % (
                self.name,
                self.description,
                self.created,
                self.modified,
                self.project_id,
            )
        )


class ProjectViewData(Base):
    __tablename__ = "project_view_data"

    record_id = Column(Integer, primary_key=True)

    view_id = Column(Integer, ForeignKey("project_view.view_id"))

    accident_year = Column(Integer)

    calendar_year = Column(Integer)

    paid_loss = Column(Float)

    reported_loss = Column(Float)

    case_outstanding = Column(Float)


class IndexTable(Base):
    __tablename__ = "index"

    index_id = Column(Integer, primary_key=True)

    name = Column(String)

    description = Column(String)

    scope = Column(
        String  # should be 'project' or 'global'
    )

    project_id = Column(String, ForeignKey("project.project_id"))

    project = relationship("ProjectTable", back_populates="index")

    def __repr__(self):
        return (
            "IndexTable("
            "name='%s', "
            "description='%s', "
            "scope='%s', "
            "project_id='%s'"
            ")>" % (self.name, self.description, self.scope, self.project_id)
        )


class IndexValuesTable(Base):
    __tablename__ = "index_values"

    value_id = Column(Integer, primary_key=True)

    index_id = Column(Integer, ForeignKey("index.index_id"))

    year = Column(Integer)

    change = Column(Float)

    def __repr__(self):
        return "IndexValueTable(index_id='%s', year='%s', change='%s')>" % (
            self.index_id,
            self.year,
            self.change,
        )


# The geographic tables describe databases created before schema version 1.
LegacyBase = declarative_base()


class LocationTable(LegacyBase):
    __tablename__ = "location"

    location_id = Column(Integer, primary_key=True)

    hierarchy = Column(String)

    country = relationship(
        "CountryTable", back_populates="location", cascade="all, delete"
    )

    state = relationship("StateTable", back_populates="location", cascade="all, delete")

    lob = relationship("LOBTable", back_populates="location", cascade="all, delete")

    def __repr__(self):
        return "LocationTable(hierarchy='%s')>" % (self.hierarchy)


class CountryTable(LegacyBase):
    __tablename__ = "country"

    country_id = Column(Integer, primary_key=True)

    project_id = Column(String, ForeignKey(ProjectTable.project_id))

    location_id = Column(
        Integer, ForeignKey("location.location_id", ondelete="CASCADE")
    )

    country_name = Column(String)

    location = relationship("LocationTable", back_populates="country")

    state = relationship("StateTable", back_populates="country", cascade="all, delete")

    def __repr__(self):
        return (
            "CountryTable("
            "project_id='%s', "
            "location_id='%s', "
            "country_name='%s', "
            "project_id='%s'"
            ")>"
            % (self.project_id, self.location_id, self.country_name, self.project_id)
        )


class StateTable(LegacyBase):
    __tablename__ = "state"

    state_id = Column(Integer, primary_key=True)

    location_id = Column(
        Integer, ForeignKey("location.location_id", ondelete="CASCADE")
    )

    country_id = Column(Integer, ForeignKey("country.country_id", ondelete="CASCADE"))

    project_id = Column(String, ForeignKey(ProjectTable.project_id))

    state_name = Column(String)

    country = relationship("CountryTable", back_populates="state")

    location = relationship(
        "LocationTable", back_populates="state", cascade="all, delete"
    )

    def __repr__(self):
        return (
            "StateTable("
            "location_id='%s'"
            "country_id='%s', "
            "location_id='%s', "
            "state_name='%s', "
            "project_id='%s', "
            ")>"
            % (
                self.location_id,
                self.country_id,
                self.location_id,
                self.state_name,
                self.project_id,
            )
        )


class LOBTable(LegacyBase):
    __tablename__ = "lob"

    lob_id = Column(Integer, primary_key=True)

    lob_type = Column(String)

    location_id = Column(
        Integer, ForeignKey("location.location_id", ondelete="CASCADE")
    )

    project_id = Column(String, ForeignKey(ProjectTable.project_id))

    location = relationship("LocationTable", back_populates="lob")

    def __repr__(self):
        return "LOBTable(lob_type='%s', location_id='%s', project_id='%s')>" % (
            self.lob_type,
            self.location_id,
            self.project_id,
        )
