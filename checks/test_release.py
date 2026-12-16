"""Black-box recovery drills against isolated snapshots."""
import shutil
import subprocess
from pathlib import Path

import duckdb
import pytest

from scripts import release
from pipeline.landing import ingest
from pipeline.source import Files


@pytest.fixture
def source(tmp_path, monkeypatch):
    monkeypatch.delenv("SOURCE_DSN", raising=False)
    return shutil.copytree("fixtures", tmp_path / "incoming")


def test_gap(source):
    with duckdb.connect() as db, pytest.raises(ValueError, match="sequence gap"):
        ingest(db, Files(source), 2)


def test_drift(source):
    file = source / "sales.csv"
    file.write_text(file.read_text().replace("refund", "refund_usd"))
    with duckdb.connect() as db, pytest.raises(ValueError, match="Schema"):
        ingest(db, Files(source), 1)


def test_conflicting_duplicate(source):
    with (source / "sales.csv").open("a") as file:
        file.write("1,A,1,2025-01-10,P1,C1,2,300,0\n")
    with duckdb.connect() as db, pytest.raises(ValueError, match="Ambiguous"):
        ingest(db, Files(source), 1)


def test_writer_lock(tmp_path, source):
    directory = tmp_path / "dev"
    directory.mkdir()
    lock = directory / "writer.lock"
    lock.touch()
    with pytest.raises(FileExistsError):
        release.release(tmp_path,"dev",1,source)
    assert lock.exists()


def test_replay_conflict_and_failed_gate(tmp_path, source, monkeypatch):
    first = release.release(tmp_path,"dev",1,source)
    current = tmp_path / "dev/published.duckdb"
    before = current.read_bytes()
    replay = release.release(tmp_path,"dev",1,source)
    assert replay["status"] == "replay" and replay["sha256"] == first["sha256"]
    file = source / "sales.csv"
    original = file.read_text()
    file.write_text(original.replace("2,100,0", "2,101,0"))
    with pytest.raises(ValueError, match="Conflicting replay"):
        release.release(tmp_path,"dev",1,source)
    file.write_text(original)
    real_build = release.build

    def corrupt(*args):
        changed = real_build(*args)
        with duckdb.connect(str(args[1])) as db:
            db.execute("update fact_sales set net=net+refund where sale_id='B'")
        return changed

    with monkeypatch.context() as m:
        m.setattr(release, "build", corrupt)
        with pytest.raises(subprocess.CalledProcessError) as exc:
            release.release(tmp_path,"dev",2,source)
        assert exc.value.returncode == 1
        assert "pytest" in exc.value.cmd
        assert any('test_facts' in p.read_text() and '<failure' in p.read_text()
                   for p in tmp_path.glob("dev/runs/2-*/junit.xml"))
    assert current.read_bytes() == before
    assert release.release(tmp_path,"dev",2,source)["status"] == "published"
