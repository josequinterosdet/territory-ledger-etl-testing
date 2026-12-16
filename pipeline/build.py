import os
import shutil
import subprocess
from contextlib import ExitStack
from pathlib import Path

import duckdb

from .landing import ingest
from .source import connect


def build(current, candidate, batch, evidence, fixtures="fixtures", *, transform_only=False):
    if current.exists():
        shutil.copyfile(current, candidate)
    with ExitStack() as stack:
        source = connect(stack, os.getenv("SOURCE_DSN"), fixtures)
        with duckdb.connect(str(candidate)) as db:
            changed = ingest(db, source, batch)
    dbt("run" if transform_only else "build", candidate, evidence)
    return changed


def dbt(command, candidate, evidence):
    env = dict(os.environ, WAREHOUSE_FILE=str(candidate.resolve()),
               DBT_SEND_ANONYMOUS_USAGE_STATS="false", DBT_LOG_PATH=str(evidence.resolve() / "logs"))
    subprocess.run(["dbt",command,"--project-dir","warehouse","--profiles-dir","warehouse",
                    "--target-path",str(evidence.resolve() / "dbt"),"--no-use-colors"],
                   env=env, check=True)
