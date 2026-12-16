"""Run isolated corruption experiments on a disposable database copy."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

CASES = {
    "offsetting_credits": "UPDATE settlement_balance SET cents=cents+CASE WHEN sale_id='A' THEN 100 ELSE -100 END WHERE sale_id IN ('A','B')",
    "wrong_account": "UPDATE settlement_balance SET account_id='C2' WHERE sale_id='B'",
    "incorrect_doctor": "UPDATE dim_account SET doctor_id='MD9' WHERE account_id='C2'",
    "wrong_pharmacy": "UPDATE dim_account SET pharmacy='Wrong' WHERE account_id='C2'",
    "closed_current_account": "UPDATE dim_account SET valid_until=DATE '2025-01-01' WHERE account_id='C2'",
    "missing_checkpoint": "DELETE FROM batches WHERE batch=2",
    "duplicate_month": "INSERT INTO monthly_sales SELECT * FROM monthly_sales LIMIT 1",
    "missed_refund": "UPDATE fact_sales SET net=net+refund WHERE sale_id='B'"
}


def probe():
    import duckdb
    result = {}
    with TemporaryDirectory() as folder:
        db = Path(folder) / "target.duckdb"
        xml = Path(folder) / "result.xml"
        for name, query in CASES.items():
            shutil.copyfile("evidence/sample.duckdb", db)
            with duckdb.connect(str(db)) as con:
                con.execute(query)
            run = subprocess.run([sys.executable,"-m","pytest","quality/tests","-q",f"--junitxml={xml}"],
                                 env=dict(os.environ,WAREHOUSE_FILE=str(db),GX_ANALYTICS_ENABLED="False"),
                                 stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            if run.returncode not in (0,1):
                raise RuntimeError(run.stdout)
            tree = ET.parse(xml)
            if tree.findall(".//error") or tree.findall(".//skipped"):
                raise RuntimeError(run.stdout)
            result[name] = [t.get("name") for t in tree.findall(".//testcase") if t.find("failure") is not None]
            print(name,result[name],flush=True)
    return result


if __name__ == "__main__":
    findings = probe()
    print(json.dumps(findings,indent=2))
    sys.exit(0 if all(findings.values()) else 1)
