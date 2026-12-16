import json
import os

import duckdb
import pytest

from quality.repository import BASE


@pytest.fixture(scope="session")
def db():
    with duckdb.connect(os.environ["WAREHOUSE_FILE"], read_only=True) as conn:
        yield conn


@pytest.fixture(scope="session")
def batch(db):
    return db.execute("select max(batch) from batches").fetchone()[0]


@pytest.fixture(scope="session")
def expected(batch):
    cases = json.loads((BASE / "expected.json").read_text())
    case = cases[str(batch)]
    if batch == 3:
        case["facts"] = cases["2"]["facts"] + case["add_facts"]
    return case
