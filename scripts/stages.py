"""Persist batch snapshots between independent Compose invocations."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from uuid import uuid4

from pipeline.build import build, dbt
from scripts.release import gate
from scripts.seed import seed

BASE = Path("artifacts/staged")
CURRENT = BASE / "current"
SUITES = {
    "regression": "",
    "smoke": "test_net_total or test_fact_contract or test_bi_grain",
    "reconciliation": "test_raw_parity or test_facts or test_net_total or test_bi_grain or settlement_match",
    "data-quality": "test_control or test_zero_violations or test_fact_contract or test_rejects",
    "incremental": "test_event_replay or test_type_one or test_type_two or test_facts or test_rejects or batch_ledger",
}


def active():
    if not CURRENT.exists():
        raise SystemExit("Run run-etl before testing.")
    return BASE / CURRENT.read_text().strip()


def transform():
    root = BASE / uuid4().hex
    root.mkdir(parents=True)
    CURRENT.unlink(missing_ok=True)
    for env in ("dev", "prod"):
        previous = root / env / "empty.duckdb"
        for number in (1, 2, 3):
            stage = root / env / str(number)
            stage.mkdir(parents=True)
            target = stage / "snapshot.duckdb"
            print(f"Transforming {env} batch {number}")
            build(previous, target, number, stage, transform_only=True)
            previous = target
    CURRENT.write_text(root.name)
    print(f"Prepared six snapshots in {root}")


def validate(suite):
    source = active()
    run = source / "tests" / uuid4().hex
    run.mkdir(parents=True)
    (source / "last-test").write_text(run.name)
    (run / "suite.txt").write_text(suite)
    for env in ("dev", "prod"):
        for number in (1, 2, 3):
            snapshot = source / env / str(number) / "snapshot.duckdb"
            folder = run / env / "runs" / str(number)
            folder.mkdir(parents=True)
            info = dict(environment=env, batch=number, status="failed",
                        started=datetime.now(timezone.utc).isoformat())
            try:
                if suite == "regression":
                    dbt("test", snapshot, folder)
                selection = ["-k", SUITES[suite]] if SUITES[suite] else []
                gate(snapshot, folder, *selection)
                info.update(status="passed", sha256=hashlib.sha256(snapshot.read_bytes()).hexdigest())
            finally:
                (folder / "release.json").write_text(json.dumps(info, indent=2))
    if suite == "regression":
        subprocess.run([sys.executable, "-m", "pytest", "checks", "-q",
                        f"--junitxml={run}/recovery.xml"], check=True)
        subprocess.run([sys.executable, "-m", "scripts.dashboard"], check=True,
                       env=dict(os.environ, DASHBOARD_DB=str(source / "prod/3/snapshot.duckdb")))
        with (run / "dashboard.tap").open("w") as log:
            subprocess.run(["node","--test","bi/test.cjs"], stdout=log, check=True)
        shutil.copyfile("territory-ledger.html", run / "dashboard.html")
    (run / "PASS").touch()
    print(f"Passed {suite}. Evidence: {run}")


def report():
    source = active()
    marker = source / "last-test"
    if not marker.exists():
        raise SystemExit("Run test before report.")
    run = source / "tests" / marker.read_text().strip()
    subprocess.run([sys.executable, "-m", "scripts.report"], check=True,
                   env=dict(os.environ, REPORT_ROOT=str(run)))
    shutil.copyfile(run / "report.html", "artifacts/report.html")
    print("Open artifacts/report.html")
    if not (run / "PASS").exists():
        raise SystemExit("Incomplete or failed suite. See the report.")
    if (run / "dashboard.html").exists():
        shutil.copyfile(run / "dashboard.html", "artifacts/dashboard.html")
        print("Open artifacts/dashboard.html")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["seed","run-etl","test","report","run-etl-validations"])
    selection = parser.add_mutually_exclusive_group()
    for suite in SUITES:
        selection.add_argument("--"+suite, dest="suite", action="store_const", const=suite)
    args = parser.parse_args()
    if args.suite and args.stage != "test":
        parser.error("Suite flags apply to test only")
    if args.stage == "run-etl-validations":
        seed()
        transform()
        try:
            validate("regression")
        finally:
            report()
    elif args.stage == "test":
        validate(args.suite or "regression")
    else:
        {"seed":seed,"run-etl":transform,"report":report}[args.stage]()


if __name__ == "__main__":
    BASE.mkdir(parents=True, exist_ok=True)
    lock = BASE / "writer.lock"
    try:
        lock.touch(exist_ok=False)
    except FileExistsError:
        raise SystemExit("Staged run already active. Check artifacts/staged/writer.lock.")
    try:
        main()
    finally:
        lock.unlink()
