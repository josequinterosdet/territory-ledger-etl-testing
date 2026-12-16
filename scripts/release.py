"""Single-writer release coordinator. The test package never imports pipeline code."""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from pipeline.build import build


def gate(candidate, evidence, *selection):
    subprocess.run([sys.executable, "-m", "pytest", "quality/tests", "-q", *selection,
                    f"--junitxml={evidence}/junit.xml", f"--alluredir={evidence}/allure"],
                   env=dict(os.environ, WAREHOUSE_FILE=str(candidate.resolve()),
                            GX_ANALYTICS_ENABLED="False"), check=True)


def release(root, env, batch, fixtures="fixtures"):
    if env not in ("dev", "prod") or batch not in (1,2,3):
        raise ValueError("Unknown environment or batch")
    directory = Path(root) / env
    current = directory / "published.duckdb"
    evidence = directory / "runs" / f"{batch}-{uuid4().hex}"
    evidence.mkdir(parents=True)
    info = dict(environment=env, batch=batch, status="blocked",
                started=datetime.now(timezone.utc).isoformat())
    try:
        lock = directory / "writer.lock"
        lock.touch(exist_ok=False)
        try:
            with TemporaryDirectory(dir=directory) as tmp:
                candidate = Path(tmp) / "candidate.duckdb"
                info["changed"] = build(current, candidate, batch, evidence, fixtures)
                gate(candidate, evidence)
                if info["changed"]:
                    os.replace(candidate, current)
                info.update(status="published" if info["changed"] else "replay",
                            sha256=sha256(current.read_bytes()).hexdigest())
        finally:
            lock.unlink()
    finally:
        (evidence / "release.json").write_text(json.dumps(info, indent=2))
    return info


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", choices=["dev","prod"], default="dev")
    parser.add_argument("--root", type=Path, default=Path("artifacts"))
    parser.add_argument("--batch", type=int, choices=[1,2,3])
    args = parser.parse_args()
    for number in ([args.batch] if args.batch else [1,2,3]):
        print(release(args.root, args.env, number), flush=True)
