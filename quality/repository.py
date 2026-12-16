from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent


def rows(db, query):
    return [[v.isoformat() if isinstance(v, date) else v for v in row]
            for row in db.execute(query).fetchall()]
