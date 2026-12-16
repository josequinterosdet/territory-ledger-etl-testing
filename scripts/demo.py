"""Run a fresh warehouse verification and export human-readable evidence."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from uuid import uuid4

import psycopg

output = Path("artifacts")
root = output / "docker" / uuid4().hex
root.mkdir(parents=True)
env = dict(os.environ, REPORT_ROOT=str(root))
print(f"Run folder: {root}")


def run(module, *args):
    subprocess.run([sys.executable, "-m", module, *args], env=env, check=True)


if env.get("SOURCE_DSN"):
    with psycopg.connect(env["SOURCE_DSN"]) as db:
        seeded = db.execute("SELECT to_regnamespace('rx_source') IS NOT NULL").fetchone()[0]
    if not seeded:
        run("scripts.seed")
    print("Using PostgreSQL source")
else:
    print("Using CSV source")

try:
    for name in ("dev", "prod"):
        run("scripts.release", "--env", name, "--root", str(root))
    run("pytest", "checks", "-q", f"--junitxml={root}/recovery.xml")
    env["DASHBOARD_DB"] = str(root / "prod" / "published.duckdb")
    run("scripts.dashboard")
    subprocess.run(["node", "--test", "bi/test.cjs"], check=True)
    shutil.copyfile("territory-ledger.html", root / "dashboard.html")
finally:
    run("scripts.report")

for filename in ("dashboard.html", "report.html"):
    shutil.copyfile(root / filename, output / filename)
print("PASS | Open artifacts/report.html and artifacts/dashboard.html")
