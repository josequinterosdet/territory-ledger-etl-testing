"""Build a portable, offline release report from observed evidence."""
import os
from pathlib import Path
import json
from html import escape
from xml.etree import ElementTree as ET

root = Path(os.getenv("REPORT_ROOT", "artifacts"))
cards = []
for path in sorted(root.glob("*/runs/*/release.json")):
    run = json.loads(path.read_text())
    folder = path.parent
    xml = folder / "junit.xml"
    checks = ET.parse(xml).findall(".//testcase") if xml.exists() else []
    dbt = folder / "dbt/run_results.json"
    results = json.loads(dbt.read_text())["results"] if dbt.exists() else []
    rows = [(x["unique_id"],x["status"]) for x in results if x["unique_id"].startswith("test.")]
    rows += [(t.get("name"),"pass" if not any(t.find(k) is not None for k in ("failure","error","skipped"))
              else "review") for t in checks]
    names = "".join(f"<tr><td>{escape(name)}</td><td>{escape(status)}</td></tr>" for name,status in rows)
    cards.append(f"""<details><summary>{escape(run['environment'].upper())} &nbsp; / &nbsp; Batch {run['batch']}
    <b>{escape(run['status'])}</b></summary><p>{run['started']} · {len(rows)} checks</p>
    <table>{names}</table><p>SHA-256 &nbsp; {run.get('sha256','Unavailable')}</p></details>""")

suite_file = root / "suite.txt"
if suite_file.exists():
    state = "Passed" if (root / "PASS").exists() else "Incomplete or failed"
    cards.insert(0, f"<p>{escape(suite_file.read_text())} · {state}</p>")
    if (root / "dashboard.tap").exists():
        cards.append("<p>Dashboard checks · see dashboard.tap for results</p>")
recovery = root / "recovery.xml"
if recovery.exists():
    suite = ET.parse(recovery).find("testsuite")
    cards.append(f"<p>Recovery suite · {suite.get('tests')} tests · {suite.get('failures')} failures · {suite.get('errors')} errors</p>")
page = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Territory Ledger ETL Testing | Release evidence</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><style>
body{background:#f1f5f6;color:#173447;font:16px/1.6 system-ui;max-width:850px;margin:6vw auto;padding:20px}
details{background:white;border-left:4px solid #098379;padding:16px;margin:10px 0}
summary{cursor:pointer;font-weight:600}b{float:right;color:#076b64}p,td{overflow-wrap:anywhere}
td{border-bottom:1px solid #dae3e9;padding:6px}table{width:100%;font:14px monospace;table-layout:fixed}
td:last-child{width:70px}h1{letter-spacing:-1px}</style>
<main><small>PHARMACY SALES &nbsp; / &nbsp; SYNTHETIC DATA</small><h1>Warehouse release evidence</h1>
<p>Select a run to inspect its dbt and Pytest checks. Dev and prod are local environments.</p>"""
(root / "report.html").write_text(page + "".join(cards) + "</main></html>", encoding="utf-8")
