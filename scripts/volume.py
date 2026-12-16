"""Isolated, deterministic reconciliation exercise. No pipeline or network required."""
import json
import duckdb

with duckdb.connect() as db:
    db.execute("set threads=2")
    db.execute("set memory_limit='512MB'")
    db.execute("""create table src as
        select i as sale_id, (i%19+1)*125 as cents from range(1,1000001) t(i)""")
    db.execute("create table dst as from src")
    db.execute("update dst set cents=cents+case when sale_id=42 then 100 else -100 end where sale_id in (42,900001)")
    before, after = [db.execute(f"select count(*),sum(cents) from {t}").fetchone() for t in ('src','dst')]
    issues = db.execute("""select sale_id,s.cents,d.cents from src s full join dst d using(sale_id)
                          where s.cents is distinct from d.cents order by 1""").fetchall()
    if before != after or [x[0] for x in issues] != [42,900001]:
        raise RuntimeError("Unexpected reconciliation outcome")
    print(json.dumps(dict(source=before,target=after,mismatches=issues),indent=2))
