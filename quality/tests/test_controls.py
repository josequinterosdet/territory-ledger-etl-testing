import pytest

from quality.catalog import load_catalog


@pytest.mark.parametrize("control",load_catalog(),ids=lambda c: c["rule"])
def test_control(db,control):
    issues = db.execute(control["sql"]).fetchmany(10)
    assert not issues, f"{control['id']} | {control['owner']} | {issues}"
