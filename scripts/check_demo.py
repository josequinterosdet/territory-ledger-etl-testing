"""Check the actual bind-mounted results after a Compose run."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET

root = Path("artifacts")
runs = [p for p in (root / "docker").iterdir() if p.is_dir()]
latest = max(runs, key=lambda d: d.stat().st_mtime_ns)
for file in ("dashboard.html", "report.html"):
    assert (root/file).read_bytes() == (latest/file).read_bytes()
assert (root/"report.html").read_text().count("<details>") == 6
assert "__ROWS__" not in (root/"dashboard.html").read_text()
assert len(ET.parse(latest/"recovery.xml").findall(".//testcase")) == 9
for env in ("dev","prod"):
    manifests = list((latest/env/"runs").glob("*/release.json"))
    assert len(manifests) == 3
    for path in manifests:
        assert json.loads(path.read_text())["status"] == "published"
        tests = ET.parse(path.parent/"junit.xml").findall(".//testcase")
        assert len(tests) == 27
        results = json.loads((path.parent/"dbt/run_results.json").read_text())["results"]
        assert sum(r["unique_id"].startswith("test.") and r["status"]=="pass" for r in results)==11
print("Verified fresh releases, report and dashboard", latest)
