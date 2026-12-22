"""Tools kept by hand, one YAML file each in tools/."""
import datetime as dt
import json
from pathlib import Path
from typing import List, Tuple

import yaml
from jsonschema import Draft202012Validator, FormatChecker

from .disciplines import DISCIPLINES

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "tools"
SCHEMA = json.loads((ROOT / "schema" / "tool.schema.json").read_text(encoding="utf-8"))
# The allowed disciplines are the shared STEMEd+ list, not a copy in the schema file.
SCHEMA["properties"]["disciplines"]["items"] = {"enum": list(DISCIPLINES)}
REVIEW_AFTER_DAYS = 365   # every listing gets a yearly look

# PhET's own browse pages, by STEMEd+ discipline. A hand-made map, checked against PhET's site;
# nothing is copied from PhET.
PHET = "https://phet.colorado.edu/en/simulations/filter?type=html&subjects="
PHET_SUBJECTS = {
    "Physics": "physics",
    "Chemistry": "chemistry",
    "Mathematics": "math-and-statistics",
    "Earth Science": "earth-and-space",
    "Astronomy & Space Science": "earth-and-space",
    "Bioscience": "biology",
}


def _plain(value):
    """YAML reads dates as date objects; the schema and the site want strings."""
    if isinstance(value, dt.date):
        return value.isoformat()
    if isinstance(value, list):
        return [_plain(v) for v in value]
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    return value


def load(folder: Path = FOLDER) -> Tuple[List[Tuple[str, dict]], List[str]]:
    """(slug, entry) for every valid file, and a list of problems."""
    validator = Draft202012Validator(SCHEMA, format_checker=FormatChecker())
    entries, problems, urls = [], [], {}
    for path in sorted(folder.glob("*.yml")):
        try:
            data = _plain(yaml.safe_load(path.read_text(encoding="utf-8")))
        except yaml.YAMLError as exc:
            problems.append(f"{path.name}: not valid YAML ({exc})")
            continue
        errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
        for e in errors:
            where = ".".join(str(p) for p in e.path) or "(file)"
            problems.append(f"{path.name}: {where}: {e.message}")
        if errors:
            continue
        key = data["url"].rstrip("/").lower()
        if key in urls:
            problems.append(f"{path.name}: same link as {urls[key]}")
            continue
        urls[key] = path.name
        entries.append((path.stem, data))
    return entries, problems


def phet_links(e: dict) -> List[dict]:
    if not e.get("phet"):
        return []
    seen, out = set(), []
    for d in e.get("disciplines", []):
        slug = PHET_SUBJECTS.get(d)
        if slug and slug not in seen:
            seen.add(slug)
            out.append({"label": d, "url": PHET + slug})
    return out


def to_record(slug: str, e: dict, today: dt.date) -> dict:
    review = []
    if e["checked"] < (today - dt.timedelta(days=REVIEW_AFTER_DAYS)).isoformat():
        review.append(f"last checked {e['checked']}")
    if e.get("review_note"):
        review.append(e["review_note"])
    return {
        "id": f"tool:{slug}",
        "title": e["name"],
        "maker": e["maker"],
        "maker_type": e["maker_type"],
        "partners": e.get("partners", ""),
        "url": e["url"],
        "kind": e["kind"],
        "teaching_materials": e.get("teaching_materials", []),
        "access": e["access"],
        "license": e.get("license", ""),
        "extras": e.get("extras", ""),
        "ads": e.get("ads", []),
        "accounts": e["accounts"],
        "awards": e.get("awards", []),
        "types": e["types"],
        "levels": e["levels"],
        "disciplines": e.get("disciplines", []),
        "all_fields": not e.get("disciplines"),
        "languages": e.get("languages", []),
        "summary": e["summary"],
        "phet": phet_links(e),
        "checked": e["checked"],
        "review": review,
        "file": f"tools/{slug}.yml",
    }
