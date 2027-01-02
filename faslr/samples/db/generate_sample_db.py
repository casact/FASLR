"""Rebuild the tutorial and test database in the working directory."""

import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))


import pandas as pd
from sqlalchemy.orm import sessionmaker

import faslr.utilities  # noqa: F401
from faslr.constants import SAMPLE_DB_NAME
from faslr.database.schema import (
    ProjectViewData,
    ProjectViewTable,
)
from faslr.project.manager import ProjectManager
from faslr.samples.db.index import insert_index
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
manager = ProjectManager(db_name, create=True)
session = sessionmaker(bind=manager.engine)()
country = manager.save("folder", "USA")
state = manager.save("folder", "Texas", country)
auto = manager.save("segment", "Auto", state)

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
    project_id=auto,
)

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
