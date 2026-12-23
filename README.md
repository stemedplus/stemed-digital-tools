# STEMEd+ Digital Tools

Free and open digital tools for STEM+ teaching (simulations, virtual labs, data and mapping
tools, curricula, and research software with teaching materials), each from a trusted maker and
written up by hand.

🔎 **Website:** https://stemedplus.github.io/stemed-digital-tools/

## What we include

A tool is listed only if it meets all of these:

1. **Trusted maker.** A federal agency, a federally funded project (with an award number we can
   check), a professional society, an accredited college or university, or a nonprofit whose
   materials have expert review. For open-source software, governance by a nonprofit foundation
   counts. A tool led by a university and built with a company counts when it is open or free.
   An **independent developer** (a named person or small team, not a company) counts too, when a
   maintainer has confirmed on the tool's own pages that it has **no advertising or tracking
   cookies**, **nothing to buy** (no premium plan or upsells), and **doesn't sell or share users'
   data**, and that it has a privacy policy and a way to reach the developer. No companies, and
   nothing predatory. If any of that changes, the listing comes down.
2. **Free.** The core of the tool costs nothing. Anything that costs money is labelled (`extras`).
3. **Open or free, said plainly.** `access: Open` means an open license or open source (name it
   in `license`); `access: Free to use` means no cost but not openly licensed.
4. **Two kinds.** `Made for teaching`, or `Research tool for teaching`: research software that is
   widely taught, listed only with free `teaching_materials` from a trusted group.
5. **Still working.** Links are checked weekly, NSF award numbers are confirmed with NSF, and
   every listing gets a yearly review.
6. **Ads, only without tracking, and never for K-12.** A tool may show a few kinds of ads:
   non-personalised display ads, sponsor messages, or ads for the developer's other work. Its
   listing says **Has ads** and names the kind (`ads`). Personalised (tracking) ads are never
   allowed, and a tool with ads is not listed for elementary, middle, or high school.

## No scraping

Listings are written by people. The only automatic checks use official, public services:

| Check | How | When |
|---|---|---|
| NSF awards | NSF's public [Award Search API](https://resources.research.gov/common/webapi/awardapisearch-v1.htm) confirms each NSF award number and shows its title | New numbers at once; all of them on Mondays |
| Links | Each tool's own address (and its teaching materials) is asked whether it still answers, as a browser does; nothing on the page is read | New links at once; all of them on Mondays |
| PhET | Listings with `phet: true` link to PhET's own browse pages by field, from a hand-made map in `stemed_tools/tools.py` | Never fetched |

A link that stops answering, an NSF number NSF does not know, a `review_note`, or a listing not
checked in a year appears under "For maintainers" at the foot of the site.

## A listing

```yaml
name: PhET Interactive Simulations
maker: PhET Interactive Simulations, University of Colorado Boulder
maker_type: College or university   # Federal agency, Federally funded project, Professional society,
                                    # College or university, Reviewed nonprofit, Open-source foundation,
                                    # University-led partnership, Independent developer
                                    # (an Independent developer also needs `independent`: see below)
url: https://phet.colorado.edu/
kind: Made for teaching             # or Research tool for teaching (then teaching_materials is required)
access: Open                        # or Free to use
license: CC BY 4.0 (simulations)    # required when access is Open
accounts: No account needed         # Teacher account only, Free account for everyone
types: [Simulation, Interactive]
levels: [Elementary, Middle school, High school, Undergraduate]
disciplines: [Physics, Chemistry, Mathematics, Earth Science, Astronomy & Space Science, Bioscience]
phet: true
summary: Research-based simulations that run in a browser, with teacher-submitted activities for each.
checked: 2026-12-07
```

An Independent developer's listing also records what a maintainer confirmed, and can have no `extras`:

```yaml
independent:
  no_tracking: true
  no_paid_tiers: true
  no_data_sale: true
  privacy_policy: https://example.org/privacy/
  contact: https://example.org/contact/
```

Optional: `partners`, `extras`, `ads` (`[Non-personalised display ads]`, `[Sponsor messages]`, or
`[Ads for the developer's other work]`), `awards` (`- {agency: NSF, id: "1544495"}`), `teaching_materials`
(`- {name, url, by}`), `languages`, `review_note`. The full rules are in
[`schema/tool.schema.json`](schema/tool.schema.json), and every file is checked automatically.

## Add or correct a listing

* **Suggest a tool:** use the [Suggest a tool](../../issues/new?template=suggest_tool.yml) form.
* **Report a correction:** use the [Correct a listing](../../issues/new?template=update_tool.yml) form,
  or the "Report a correction" link on any listing.
* **No GitHub account?** Email the maintainer at libarkin@msu.edu.
* **Edit directly:** add or change a file in [`tools/`](tools/) and open a pull request.

## Running it

Python 3.10+ with PyYAML and jsonschema (`pip install -r requirements.txt`).

```bash
python -m unittest discover -s tests -t .      # tests (no network)
python -m stemed_tools --validate              # check the files in tools/
python -m stemed_tools --out output --offline  # build the site without any lookups
```

`.github/workflows/update.yml` builds and publishes every day, carrying first-seen dates, link
checks, and NSF lookups over from the published `tools.json`, so the repository never needs data
commits. Turn it on once in **Settings → Pages → Source: GitHub Actions**.

## License

Code: MIT. Listings in `tools/`: [CC BY 4.0](tools/LICENSE.md). The tools themselves belong to
their makers. Disciplines come from the STEMEd+ discipline list shared across STEMEd+ Commons
([stemedplus-theme](https://github.com/stemedplus/stemedplus-theme)).
