# Generates the example database (used for tutorials, testing)

import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))


import pandas as pd
from sqlalchemy.orm import sessionmaker

import faslr.utilities  # noqa: F401
from faslr.constants import SAMPLE_DB_NAME
from faslr.hierarchy import ProjectStore
from faslr.schema import (
    IndexTable,
    IndexValuesTable,
    ProjectViewData,
    ProjectViewTable,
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
store = ProjectStore(db_name, create=True)
session = sessionmaker(bind=store.engine)()
country = store.save("folder", "USA")
state = store.save("folder", "Texas", country)
auto = store.save("segment", "Auto", state)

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

df_steady_state["view_id"] = project_view.view_id

data_list = df_steady_state.to_dict("records")

obj_list = []
for record in data_list:
    data_obj = ProjectViewData(**record)
    obj_list.append(data_obj)

session.add_all(obj_list)


def insert_index(
    index: dict,
    scope: str,  # 'Global' or 'Project'
) -> None:

    new_index = IndexTable(
        name=index["Name"][0], description=index["Description"][0], scope=scope
    )

    session.add(new_index)
    session.flush()

    df_index = pd.DataFrame(data={"year": index["Origin"], "change": index["Change"]})
    df_index["index_id"] = new_index.index_id

    change_list = df_index.to_dict("records")

    obj_list = []
    for record in change_list:
        data_obj = IndexValuesTable(**record)
        obj_list.append(data_obj)

    session.add_all(obj_list)


indexes_to_add = [
    XYZ_RATE_INDEX,
    XYZ_TREND_INDEX,
    XYZ_TORT_INDEX,
]

for index in indexes_to_add:
    insert_index(index=index, scope="Global")

session.commit()

session.close()
