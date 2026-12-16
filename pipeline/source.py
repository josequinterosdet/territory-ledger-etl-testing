import json
from pathlib import Path

import pandas as pd
import psycopg

SCHEMAS = json.loads(Path(__file__).with_name("contracts.json").read_text())


class Files:
    def __init__(self, root):
        self.root = Path(root)

    def read(self, table, batch):
        frame = pd.read_csv(self.root / f"{table}.csv", dtype=str)
        return frame.loc[frame.batch == str(batch)].copy()


class Postgres:
    def __init__(self, conn):
        self.conn = conn

    def read(self, table, batch):
        if table not in SCHEMAS:
            raise KeyError(table)
        result = self.conn.execute(f"SELECT * FROM rx_source.{table} WHERE batch=%s", (batch,))
        return pd.DataFrame(result.fetchall(), columns=[field.name for field in result.description])


def connect(stack, dsn, fixtures):
    if not dsn:
        return Files(fixtures)
    conn = stack.enter_context(psycopg.connect(dsn))
    conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
    return Postgres(conn)
