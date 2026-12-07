"""The two automatic checks, both through official, public services. Nothing is scraped.

* NSF awards: each NSF award number is looked up in NSF's Award Search API (api.nsf.gov),
  the public service NSF offers for exactly this, to confirm the award and show its title.
* Links: once a week each tool's own address (and its teaching materials) is asked whether it
  still answers, the way a browser does when someone clicks it. Nothing on the page is read.

Results carry over from the last published tools.json between runs, so the weekly link check
and the NSF lookups do not repeat every day.
"""
import json
import time
from typing import Dict, Iterable, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

USER_AGENT = ("STEMEd+ Digital Tools link check (https://stemedplus.github.io/stemed-digital-tools/; "
              "a weekly check that each listed tool still answers)")
NSF_API = "https://api.nsf.gov/services/v1/awards/{id}.json?printFields=id,title,awardeeName,startDate,expDate"
NSF_PAGE = "https://www.nsf.gov/awardsearch/show-award/?AWD_ID={id}"


def nsf_award(award_id: str, opener=urlopen) -> Optional[dict]:
    """{id, title, awardee, start, end, url} from NSF, or None if NSF does not know the number.
    Raises on network trouble, so the caller can keep the last good answer."""
    req = Request(NSF_API.format(id=award_id), headers={"User-Agent": USER_AGENT})
    with opener(req, timeout=30) as resp:
        data = json.load(resp)
    awards = (data.get("response") or {}).get("award") or []
    if not awards:
        return None
    a = awards[0]
    return {"id": award_id, "title": a.get("title", ""), "awardee": a.get("awardeeName", ""),
            "start": a.get("startDate", ""), "end": a.get("expDate", ""), "url": NSF_PAGE.format(id=award_id)}


def nsf_lookups(ids: Iterable[str], previous: Dict[str, dict], refresh: bool, opener=urlopen) -> Dict[str, dict]:
    """NSF answers for every id: from the last run unless refresh, or new. A failed lookup keeps
    the last good answer; an id NSF does not know is marked found: False."""
    out = {}
    for award_id in sorted(set(ids)):
        if award_id in previous and not refresh:
            out[award_id] = previous[award_id]
            continue
        try:
            found = nsf_award(award_id, opener)
            out[award_id] = dict(found, found=True) if found else {"id": award_id, "found": False}
            time.sleep(0.3)
        except Exception as exc:  # noqa: BLE001 - keep the last answer, note the trouble
            out[award_id] = previous.get(award_id) or {"id": award_id, "found": None, "error": str(exc)[:120]}
    return out


def check_link(url: str, opener=urlopen) -> dict:
    """{ok, status}: ok is True if the address answers, False if it is gone (404, 410, no such host),
    None if the site would not say (some sites turn away automatic checks)."""
    for method in ("HEAD", "GET"):
        req = Request(url, method=method, headers={"User-Agent": USER_AGENT, "Range": "bytes=0-0"})
        try:
            with opener(req, timeout=25) as resp:
                return {"ok": True, "status": resp.status}
        except HTTPError as exc:
            if exc.code in (404, 410):
                return {"ok": False, "status": exc.code}
            if method == "HEAD" and exc.code in (400, 403, 405, 429, 500, 501, 503):
                continue   # some servers refuse HEAD; try a tiny GET
            return {"ok": None if exc.code in (401, 403, 429, 503) else False, "status": exc.code}
        except URLError as exc:
            return {"ok": False, "status": str(exc.reason)[:80]}
        except Exception as exc:  # noqa: BLE001 - timeouts and the like: could not confirm
            return {"ok": None, "status": type(exc).__name__}
    return {"ok": None, "status": "no answer"}


def link_checks(urls: Iterable[str], previous: Dict[str, dict], refresh: bool, today: str, opener=urlopen) -> Dict[str, dict]:
    out = {}
    for url in sorted(set(urls)):
        if url in previous and not refresh:
            out[url] = previous[url]
            continue
        out[url] = dict(check_link(url, opener), checked=today)
        if refresh:
            time.sleep(0.5)
    return out
