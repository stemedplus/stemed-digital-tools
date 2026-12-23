"""Tests for STEMEd+ Digital Tools. No network: lookups use a fake opener."""
import datetime as dt
import io
import json
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError, URLError

import yaml

from stemed_tools import build, lookups, tools

TODAY = dt.date(2026, 12, 7)
BASE = {
    "name": "Example Sim", "maker": "Example University", "maker_type": "College or university",
    "url": "https://example.edu/sim", "kind": "Made for teaching", "access": "Free to use",
    "accounts": "No account needed", "types": ["Simulation"], "levels": ["High school"],
    "summary": "A browser simulation for teaching example things.", "checked": "2026-12-01",
}


def write(folder: Path, slug: str, **changes) -> None:
    data = dict(BASE, **changes)
    (folder / f"{slug}.yml").write_text(yaml.safe_dump(data), encoding="utf-8")


class Resp(io.BytesIO):
    def __init__(self, body=b"{}", status=200):
        super().__init__(body)
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class ListingRules(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def problems(self):
        return tools.load(self.dir)[1]

    def test_valid_listing(self):
        write(self.dir, "ok")
        self.assertEqual(self.problems(), [])

    def test_research_tool_needs_teaching_materials(self):
        write(self.dir, "r", kind="Research tool for teaching")
        self.assertTrue(any("teaching_materials" in p for p in self.problems()))
        write(self.dir, "r", kind="Research tool for teaching",
              teaching_materials=[{"name": "Lesson", "url": "https://example.edu/l", "by": "Example University"}])
        self.assertEqual(self.problems(), [])

    def test_federally_funded_needs_an_award(self):
        write(self.dir, "f", maker_type="Federally funded project")
        self.assertTrue(any("awards" in p for p in self.problems()))

    def test_open_needs_a_license(self):
        write(self.dir, "o", access="Open")
        self.assertTrue(any("license" in p for p in self.problems()))

    def test_unknown_discipline_is_refused(self):
        write(self.dir, "d", disciplines=["Alchemy"])
        self.assertTrue(self.problems())

    def test_same_link_twice_is_refused(self):
        write(self.dir, "a")
        write(self.dir, "b")
        self.assertTrue(any("same link" in p for p in self.problems()))

    def test_independent_developer_needs_the_independent_checks(self):
        write(self.dir, "i", maker_type="Independent developer", maker="Ada Example")
        self.assertTrue(any("independent" in p for p in self.problems()))
        checks = {"no_tracking": True, "no_paid_tiers": True, "no_data_sale": True,
                  "privacy_policy": "https://example.org/privacy/", "contact": "https://example.org/contact/"}
        write(self.dir, "i", maker_type="Independent developer", maker="Ada Example", independent=checks)
        self.assertEqual(self.problems(), [])
        write(self.dir, "i", maker_type="Independent developer", maker="Ada Example", independent=dict(checks, no_tracking=False))
        self.assertTrue(self.problems())   # tracking: not listed
        write(self.dir, "i", maker_type="Independent developer", maker="Ada Example", independent=checks,
              extras="Pro plan, $5 a month")
        self.assertTrue(self.problems())   # nothing to buy

    def test_independent_checks_only_for_independent_developers(self):
        write(self.dir, "u", independent={"no_tracking": True, "no_paid_tiers": True, "no_data_sale": True,
                                          "privacy_policy": "https://example.org/privacy/", "contact": "x@example.org"})
        self.assertTrue(self.problems())

    def test_ads_only_named_kinds_and_never_k12(self):
        write(self.dir, "a1", levels=["Undergraduate"], ads=["Non-personalised display ads"])
        self.assertEqual(self.problems(), [])
        write(self.dir, "a1", levels=["Undergraduate"], ads=["Personalised ads"])
        self.assertTrue(self.problems())   # tracking ads: never
        write(self.dir, "a1", levels=["High school", "Undergraduate"], ads=["Sponsor messages"])
        self.assertTrue(self.problems())   # ads: not for K-12

    def test_company_maker_type_is_refused(self):
        write(self.dir, "c", maker_type="Company")
        self.assertTrue(self.problems())


class Records(unittest.TestCase):
    def test_phet_links_follow_disciplines(self):
        rec = tools.to_record("p", dict(BASE, phet=True, disciplines=["Physics", "Earth Science", "Astronomy & Space Science"]), TODAY)
        self.assertEqual([x["label"] for x in rec["phet"]], ["Physics", "Earth Science"])   # one link per PhET subject
        self.assertTrue(rec["phet"][0]["url"].endswith("subjects=physics"))

    def test_yearly_review(self):
        rec = tools.to_record("x", dict(BASE, checked="2025-11-01"), TODAY)
        self.assertTrue(any("last checked" in r for r in rec["review"]))

    def test_all_fields(self):
        self.assertTrue(tools.to_record("x", BASE, TODAY)["all_fields"])


class Lookups(unittest.TestCase):
    def test_nsf_award_found(self):
        body = json.dumps({"response": {"award": [{"id": "1544495", "title": "TeachEngineering", "awardeeName": "Univ of Colorado"}]}}).encode()
        got = lookups.nsf_award("1544495", lambda req, timeout: Resp(body))
        self.assertEqual(got["title"], "TeachEngineering")
        self.assertIn("AWD_ID=1544495", got["url"])

    def test_nsf_award_unknown(self):
        body = json.dumps({"response": {"award": []}}).encode()
        out = lookups.nsf_lookups(["1"], {}, True, lambda req, timeout: Resp(body))
        self.assertIs(out["1"]["found"], False)

    def test_nsf_network_trouble_keeps_last_answer(self):
        def boom(req, timeout):
            raise URLError("down")
        prev = {"9": {"id": "9", "found": True, "title": "Old"}}
        self.assertEqual(lookups.nsf_lookups(["9"], prev, True, boom)["9"]["title"], "Old")

    def test_link_ok_gone_and_unsure(self):
        self.assertTrue(lookups.check_link("https://a", lambda req, timeout: Resp())["ok"])

        def gone(req, timeout):
            raise HTTPError(req.full_url, 404, "Not Found", {}, None)
        self.assertIs(lookups.check_link("https://a", gone)["ok"], False)

        def refused(req, timeout):
            raise HTTPError(req.full_url, 403, "Forbidden", {}, None)
        self.assertIsNone(lookups.check_link("https://a", refused)["ok"])   # a site that turns away checks is not "broken"

    def test_links_carry_over_between_weekly_checks(self):
        calls = []

        def opener(req, timeout):
            calls.append(req.full_url)
            return Resp()
        prev = {"https://a": {"ok": True, "status": 200, "checked": "2026-11-30"}}
        out = lookups.link_checks(["https://a", "https://b"], prev, False, "2026-12-07", opener)
        self.assertEqual(calls, ["https://b"])          # only the new address is asked
        self.assertEqual(out["https://a"]["checked"], "2026-11-30")


class Build(unittest.TestCase):
    def test_build_offline_writes_the_site(self):
        with tempfile.TemporaryDirectory() as out:
            payload = build.run(Path(out), None, TODAY, offline=True)
            self.assertTrue((Path(out) / "tools.json").exists())
            self.assertTrue((Path(out) / "feeds" / "new.xml").exists())
            self.assertTrue((Path(out) / "tools.js").exists())
            html = (Path(out) / "index.html").read_text(encoding="utf-8")
            self.assertIn("PhET Interactive Simulations", html)   # plain list for search engines
            self.assertGreaterEqual(len(payload["items"]), 40)
            ids = [i["id"] for i in payload["items"]]
            self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
