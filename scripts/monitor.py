"""Read-only operational checks independent of fixture dates and expected answers."""
import argparse
from datetime import datetime, timezone
import json
from quality.catalog import load_catalog

import duckdb


def inspect(db, expected_batch, as_of, max_minutes):
    if max_minutes <= 0 or expected_batch < 1 or as_of.tzinfo is None:
        raise ValueError("Provide positive limits and a timezone-aware cutoff")
    ids = [r[0] for r in db.execute("select batch from batches order by batch").fetchall()]
    loaded = db.execute("select loaded_at from batches order by batch desc limit 1").fetchone()
    age = None if not loaded else (as_of.astimezone(timezone.utc).replace(tzinfo=None) - loaded[0]).total_seconds()/60
    failures = []
    if ids != list(range(1,expected_batch+1)):
        failures.append("unexpected_batch_sequence")
    if age is None or not 0 <= age <= max_minutes:
        failures.append("load_time_outside_window")
    for control in load_catalog():
        if db.execute(control["sql"]).fetchone():
            failures.append(control["rule"])
    rejected = dict(db.execute("select reason,count(*) from quarantine group by reason").fetchall())
    return dict(batch_ids=ids, age_minutes=age, failures=failures,review_by_reason=rejected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("database")
    parser.add_argument("--expected-batch",type=int,required=True)
    parser.add_argument("--max-minutes",type=int,required=True)
    parser.add_argument("--as-of",type=datetime.fromisoformat,default=datetime.now(timezone.utc))
    args = parser.parse_args()
    with duckdb.connect(args.database,read_only=True) as db:
        report = inspect(db,args.expected_batch,args.as_of,args.max_minutes)
    print(json.dumps(report,indent=2))
    raise SystemExit(1 if report["failures"] else 0)
