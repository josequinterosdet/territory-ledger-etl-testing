from hashlib import sha256

from .source import SCHEMAS


def ingest(db, source, batch):
    db.execute("create table if not exists batches(batch int primary key, digest varchar, loaded_at timestamp default current_timestamp)")
    last = db.execute("select coalesce(max(batch),0) from batches").fetchone()[0]
    if batch < 1 or batch > last + 1:
        raise ValueError("Batch sequence gap")
    fingerprint = sha256()
    for table, definition in SCHEMAS.items():
        frame = source.read(table, batch)
        names = [col.split()[0] for col in definition.split(",")]
        if list(frame.columns) != names or frame.isna().any().any():
            raise ValueError(f"Schema or null violation in {table}")
        if table == "sales" and frame.empty:
            raise ValueError("Missing sales batch")
        fingerprint.update(frame.astype(str).sort_values(names).to_csv(index=False).encode())
        if batch > last:
            db.execute(f"create table if not exists raw_{table} ({definition})")
            if not frame.empty:
                db.register("incoming", frame)
                db.execute(f"insert into raw_{table} select * from incoming")
                db.unregister("incoming")
    digest = fingerprint.hexdigest()
    if batch <= last:
        if db.execute("select digest from batches where batch=?", [batch]).fetchone() != (digest,):
            raise ValueError("Conflicting replay")
        return False
    if db.execute("""select sale_id from (select distinct * exclude(batch) from raw_sales)
                     group by sale_id,revision having count(*)>1""").fetchone():
        raise ValueError("Ambiguous sale revision")
    db.execute("insert into batches(batch,digest) values (?,?)", [batch, digest])
    return True
