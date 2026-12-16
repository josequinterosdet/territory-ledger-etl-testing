"""Provision the dedicated lab schema on a fresh PostgreSQL database."""
import csv
import os
from pathlib import Path

import psycopg

from pipeline.source import SCHEMAS

with psycopg.connect(os.environ["SOURCE_DSN"]) as db:
    db.execute("CREATE SCHEMA rx_source")
    for table, definition in SCHEMAS.items():
        db.execute(f"CREATE TABLE rx_source.{table} ({definition})")
        with Path(f"fixtures/{table}.csv").open() as stream:
            rows = csv.reader(stream)
            next(rows)
            with db.cursor().copy(f"COPY rx_source.{table} FROM STDIN") as writer:
                for row in rows:
                    writer.write_row(row)
