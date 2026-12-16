import pytest

from quality.repository import BASE, rows


@pytest.mark.parametrize("table", ["sales","crm","products","prices","channel","settlements","crosswalk"])
def test_raw_parity(db, batch, table):
    path = str(BASE.parent / "fixtures" / f"{table}.csv")
    header = db.execute("select * from read_csv_auto(?) limit 0", [path]).description
    columns = db.execute(f"select * from raw_{table} limit 0").description
    assert [c[0] for c in header] == [c[0] for c in columns]
    query = f"""
        with src as (select * from read_csv_auto(?) where batch<=?),
             dest as (select * from raw_{table})
        select 'missing', * from (select * from src except all select * from dest)
        union all
        select 'extra', * from (select * from dest except all select * from src)
        limit 10
    """
    assert not db.execute(query, [path, batch]).fetchall()


@pytest.mark.parametrize("rule", ["reconcile","temporal","overlap"])
def test_zero_violations(db, rule):
    assert rows(db, (BASE / "sql" / f"{rule}.sql").read_text()) == []


def test_facts(db, expected):
    assert rows(db, "select * from fact_sales order by sale_id") == expected["facts"]


def test_rejects(db, expected):
    assert rows(db, "select sale_id,reason from quarantine order by sale_id") == expected["rejects"]


def test_bi_grain(db, expected):
    assert rows(db, "select * from monthly_sales order by 1,2,3") == expected["mart"]


def test_net_total(db, expected):
    assert rows(db, "select sum(net) from fact_sales") == [[expected["net"]]]


def test_type_one(db, batch):
    assert rows(db, "select * from dim_product order by 1") == [
        ["P1", "Alfa" if batch == 1 else "Alpha"], ["P2","Beta"]]


def test_type_two(db, batch):
    actual = rows(db, "select region,valid_from,valid_until from dim_account where account_id='C1' order by 2")
    assert actual == ([["East","2024-01-01",None]] if batch == 1 else
                      [["East","2024-01-01","2025-02-01"],["West","2025-02-01",None]])
