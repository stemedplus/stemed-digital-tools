"""Check every tool and write the website and feed.

    python -m stemed_tools --out output --previous https://<owner>.github.io/<repo>
    python -m stemed_tools --out output --check-links   # also re-check every link and NSF award
    python -m stemed_tools --validate                   # only check tools/*.yml

Output (all static, served by GitHub Pages):
    index.html        searchable list
    tools.json        everything listed; also carries first-seen dates, link checks, and NSF
                      lookups over to the next run
    feeds/new.xml     RSS of newly listed tools
"""
import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path
from typing import List, Optional
from urllib.request import Request, urlopen

from . import feeds, lookups, plain_list, tools
from . import stemedplus_disciplines
from .disciplines import DISCIPLINES

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema" / "tool.schema.json").read_text(encoding="utf-8"))["properties"]
ASSETS = ("tools.js", "stemedplus-commons-logo.png", "stemedplus-commons-logo-white.png", "stemedplus-theme.css", "manrope.woff")


def load_site() -> dict:
    return json.loads((ROOT / "config" / "site.json").read_text(encoding="utf-8"))


def load_previous(previous: Optional[str]) -> dict:
    """The last published tools.json (a URL or a local path). Missing means a fresh start."""
    if not previous:
        return {}
    try:
        if previous.startswith(("http://", "https://")):
            url = previous.rstrip("/") + "/tools.json"
            with urlopen(Request(url, headers={"User-Agent": lookups.USER_AGENT}), timeout=60) as resp:
                return json.load(resp)
        return json.loads(Path(previous).read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - any failure means "start fresh"
        print(f"Note: nothing carried over from {previous} ({exc}).")
        return {}


def all_urls(items: List[dict]) -> List[str]:
    urls = []
    for i in items:
        urls.append(i["url"])
        urls.extend(m["url"] for m in i["teaching_materials"])
    return urls


def run(out: Path, previous: Optional[str], today: dt.date, check_links: bool = False,
        now: Optional[dt.datetime] = None, opener=urlopen, offline: bool = False) -> dict:
    now = now or dt.datetime.combine(today, dt.time(12), tzinfo=dt.timezone.utc)
    site = load_site()
    prev = load_previous(previous)
    first_seen = {i["id"]: i.get("first_seen", today.isoformat()) for i in prev.get("items", [])}

    entries, problems = tools.load()
    if problems:
        raise SystemExit("Problems in tools/:\n  " + "\n  ".join(problems))
    items = [tools.to_record(slug, e, today) for slug, e in entries]

    if offline:
        nsf, links = prev.get("nsf", {}), prev.get("links", {})
    else:
        nsf_ids = [a["id"] for i in items for a in i["awards"] if a["agency"] == "NSF"]
        nsf = lookups.nsf_lookups(nsf_ids, prev.get("nsf", {}), check_links, opener)
        links = lookups.link_checks(all_urls(items), prev.get("links", {}), check_links, today.isoformat(), opener)

    for item in items:
        item["first_seen"] = first_seen.get(item["id"], today.isoformat())
        for a in item["awards"]:
            if a["agency"] == "NSF":
                found = nsf.get(a["id"], {})
                a.update({k: found[k] for k in ("title", "awardee", "url") if found.get(k)})
                if found.get("found") is False:
                    item["review"].append(f"NSF has no award {a['id']}")
        for url in [item["url"]] + [m["url"] for m in item["teaching_materials"]]:
            if links.get(url, {}).get("ok") is False:
                item["review"].append(f"link not answering ({links[url].get('status')}): {url}")
    items.sort(key=lambda i: i["title"].lower())

    payload = {
        "generated": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "today": today.isoformat(),
        "site": site,
        "disciplines": list(DISCIPLINES),
        "named_only": list(stemedplus_disciplines.named_only_labels()),
        "maker_types": SCHEMA["maker_type"]["enum"],
        "kinds": SCHEMA["kind"]["enum"],
        "types": SCHEMA["types"]["items"]["enum"],
        "levels": SCHEMA["levels"]["items"]["enum"],
        "accounts": SCHEMA["accounts"]["enum"],
        "review": [{"title": i["title"], "file": i["file"], "why": i["review"]} for i in items if i["review"]],
        "items": items,
        "nsf": nsf,
        "links": links,
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "tools.json").write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n",
                                    encoding="utf-8")
    index_html = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    (out / "index.html").write_text(plain_list.fill(index_html, items), encoding="utf-8")
    for name in ASSETS:
        shutil.copyfile(ROOT / "site" / name, out / name)
    feeds.write_rss(out / "feeds" / "new.xml", items, site, now)
    print(f"Wrote {len(items)} tools; {len(payload['review'])} listing(s) to re-check.")
    for r in payload["review"]:
        print(f"  {r['file']}: {'; '.join(r['why'])}")
    return payload


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path("output"))
    ap.add_argument("--previous", help="URL of the published site (or a local tools.json)")
    ap.add_argument("--check-links", action="store_true", help="re-check every link and NSF award (weekly)")
    ap.add_argument("--offline", action="store_true", help="no network: no link checks or NSF lookups")
    ap.add_argument("--validate", action="store_true", help="only check tools/*.yml")
    args = ap.parse_args(argv)
    if args.validate:
        entries, problems = tools.load()
        for p in problems:
            print(p)
        print(f"{len(entries)} valid file(s), {len(problems)} problem(s).")
        return 1 if problems else 0
    run(args.out, args.previous, dt.date.today(), check_links=args.check_links, offline=args.offline)
    return 0


if __name__ == "__main__":
    sys.exit(main())
