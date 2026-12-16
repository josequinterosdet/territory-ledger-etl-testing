"""Render the public synthetic dataset only."""
import os
import json
from pathlib import Path

import duckdb

with duckdb.connect(os.getenv("DASHBOARD_DB", "evidence/sample.duckdb"), read_only=True) as db:
    result = db.execute("""
        select f.sale_id as id, cast(sold_on as varchar) as day, region, pharmacy,
               a.account_id as account, partner_ref as partner, f.net as net,
               b.cents as credit, b.account_id as recipient
        from fact_sales f join dim_account a using(account_key)
        left join settlement_balance b using(sale_id)
        order by sold_on, id
    """)
    names = [field[0] for field in result.description]
    data = [dict(zip(names, row)) for row in result.fetchall()]
    if db.execute("select max(batch) from batches").fetchone()[0] != 3:
        raise ValueError("Dashboard requires the complete demonstration")
template = Path("bi/template.html").read_text(encoding="utf-8")
Path("territory-ledger.html").write_text(template.replace("__ROWS__",json.dumps(data).replace("<",r"\u003c")),encoding="utf-8")
