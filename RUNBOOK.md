# Runbook: Digital Tools

| | |
|---|---|
| **Site** | stemedplus.github.io/stemed-digital-tools |
| **Repository** | stemedplus/stemed-digital-tools |
| **Listings** | One YAML file per tool in `tools/` (CC BY 4.0), checked against `schema/tool.schema.json` |
| **Check / build** | `python -m stemed_tools --validate`, then `python -m stemed_tools --out output` |
| **Feed** | `feeds/new.xml` (newly listed tools) |
| **Automatic checks** | NSF Award Search API and a weekly link check (Mondays, or "Run workflow") |

**Adding a tool:** check it against "What we include" in the README, write the summary in your own
words, set `checked` to today. If anything is a judgment call, add a `review_note`.

**For maintainers list:** at the foot of the site. Fix the listing or the note, then delete the
`review_note`.

**Links that turn away automatic checks** (401, 403, 429, 503) are not reported as broken; only
404, 410, and addresses that no longer exist are.

**First-seen dates, link checks, and NSF lookups** carry over from the published `tools.json`.
