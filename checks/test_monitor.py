from datetime import timedelta, timezone
import duckdb
import pytest
from scripts.monitor import inspect


@pytest.mark.parametrize("minutes,batch,issues", [
    (30,3,[]), (31,3,["load_time_outside_window"]),
    (5,4,["unexpected_batch_sequence"]), (-1,3,["load_time_outside_window"])])
def test_delivery(minutes,batch,issues):
    with duckdb.connect("evidence/sample.duckdb", read_only=True) as db:
        time = db.execute("select loaded_at from batches where batch=3").fetchone()[0]
        report = inspect(db,batch,time.replace(tzinfo=timezone.utc)+timedelta(minutes=minutes),30)
        assert report["failures"] == issues
        assert report["review_by_reason"] == {"invalid_amount":1}
