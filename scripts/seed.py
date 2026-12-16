"""Load or verify the complete synthetic source in a single transaction."""
import csv
import os
from pathlib import Path

import psycopg

from pipeline.source import SCHEMAS


def seed():
    with psycopg.connect(os.environ["SOURCE_DSN"]) as db:
        db.execute("SELECT pg_advisory_xact_lock(742070)")
        existing = db.execute("SELECT to_regnamespace('rx_source') IS NOT NULL").fetchone()[0]
        if not existing:
            db.execute("CREATE SCHEMA rx_source")
        for table, definition in SCHEMAS.items():
            with Path(f"fixtures/{table}.csv").open(newline="", encoding="utf-8") as stream:
                reader = csv.reader(stream)
                header = next(reader)
                expected = list(reader)
            if not existing:
                db.execute(f"CREATE TABLE rx_source.{table} ({definition})")
                with db.cursor().copy(f"COPY rx_source.{table} FROM STDIN") as writer:
                    for row in expected:
                        writer.write_row(row)
            result = db.execute(f"SELECT * FROM rx_source.{table}")
            actual = sorted([str(v) for v in row] for row in result.fetchall())
            if [column.name for column in result.description] != header or actual != sorted(expected):
                raise ValueError(f"Source mismatch in {table}. Existing data left unchanged.")
            print(f"{table}: {len(actual)} rows")
    print("Verified existing fixtures." if existing else "Loaded and verified fixtures.")


if __name__ == "__main__":
    seed()
