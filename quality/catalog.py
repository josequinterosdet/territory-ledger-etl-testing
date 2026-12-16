from pathlib import Path
import re

import yaml

BASE = Path(__file__).parent


def load_catalog():
    entries = yaml.safe_load((BASE / "controls.yml").read_text())
    if not entries:
        raise ValueError("Empty control catalog")
    seen = set()
    for item in entries:
        name = item["rule"]
        if not re.fullmatch("[a-z_]+", name) or item["severity"] != "block":
            raise ValueError(item)
        if name in seen or item["id"] in seen or not item["owner"]:
            raise ValueError(item)
        seen.update((name,item["id"]))
        item["sql"] = (BASE / "sql" / (name + ".sql")).read_text()
    return entries
