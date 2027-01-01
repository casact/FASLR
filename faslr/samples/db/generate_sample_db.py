"""Rebuild the tutorial and test database in the working directory."""

import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))

from uuid import uuid4

import pandas as pd
import sqlalchemy as sa
from sqlalchemy.orm import sessionmaker

from faslr import schema
from faslr.constants import SAMPLE_DB_NAME
from faslr.samples.db.index import insert_index
from faslr.schema import (
    CountryTable,
    LOBTable,
    LocationTable,
    ProjectTable,
    ProjectViewData,
    ProjectViewTable,
    StateTable,
)
from faslr.utilities.sample import (
    XYZ_RATE_INDEX,
    XYZ_TORT_INDEX,
    XYZ_TREND_INDEX,
)

db_name = SAMPLE_DB_NAME

# If the sample database already exists, delete it.
try:
    os.remove(db_name)
except OSError:
    pass

# Create and connect to the database.
engine = sa.create_engine(
    "sqlite:///" + db_name, echo=True, connect_args={"check_same_thread": False}
)


schema.Base.metadata.create_all(engine)
session = sessionmaker(bind=engine)()

country_uuid = str(uuid4())
state_uuid = str(uuid4())
lob_uuid = str(uuid4())

new_country_project = ProjectTable(project_id=country_uuid)
new_state_project = ProjectTable(project_id=state_uuid)
new_lob_project = ProjectTable(project_id=lob_uuid)

new_country_location = LocationTable(hierarchy="country")
new_state_location = LocationTable(hierarchy="state")

session.add(new_country_project)
session.add(new_country_location)
session.add(new_lob_project)
session.add(new_state_project)
session.add(new_state_location)
session.flush()

new_country = CountryTable(
    location_id=new_country_location.location_id,
    country_name="USA",
    project_id=new_country_project.project_id,
)

session.add(new_country)
session.flush()

new_state = StateTable(
    location_id=new_state_location.location_id,
    state_name="Texas",
    country_id=new_country.country_id,
    project_id=new_state_project.project_id,
)

new_lob = LOBTable(
    lob_type="Auto",
    location_id=new_state_location.location_id,
    project_id=new_lob_project.project_id,
)

path = os.path.dirname(os.path.abspath(__file__))
df_steady_state = pd.read_csv(
    os.path.join(path, "../friedland_us_auto_steady_state.csv")
)

project_view = ProjectViewTable(
    name="Auto",
    description="Auto Steady State",
    origin="Accident Year",
    development="Calendar Year",
    columns="Paid Claims;Reported Claims",
    cumulative=True,
    project_id=new_lob_project.project_id,
)

session.add(new_state)
session.add(new_lob)
session.add(project_view)
session.flush()

df_steady_state.columns = [
    "accident_year",
    "calendar_year",
    "paid_loss",
    "reported_loss",
]

for row in df_steady_state.itertuples(index=False):
    session.add(
        ProjectViewData(
            view_id=project_view.view_id,
            accident_year=row.accident_year,
            calendar_year=row.calendar_year,
            paid_loss=row.paid_loss,
            reported_loss=row.reported_loss,
        )
    )

indexes_to_add = [
    XYZ_RATE_INDEX,
    XYZ_TREND_INDEX,
    XYZ_TORT_INDEX,
]

for index in indexes_to_add:
    insert_index(session=session, index=index, scope="Global")

session.commit()

session.close()
