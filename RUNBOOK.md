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

**An independent developer's tool:** open its home page, privacy policy, and terms yourself and
confirm each `independent` item: no advertising or tracking cookies, nothing to buy, no sale or
sharing of data, a privacy policy, and a contact.

**Ads (any maker):** read the privacy policy for an ad network. Google AdSense shows personalised
(tracking) ads unless the site has switched them off, and a policy that says vendors "use cookies to
serve ads based on your prior visits" means tracking ads: not listed. Non-personalised ads, sponsor
messages, and ads for the developer's own work can be listed, with `ads` naming the kind, and only for
Undergraduate, Graduate, or Informal and public. If any is not true, decline it kindly and invite them back if it
changes. Recheck these at the yearly review.

**For maintainers list:** at the foot of the site. Fix the listing or the note, then delete the
`review_note`.

**Links that turn away automatic checks** (401, 403, 429, 503) are not reported as broken; only
404, 410, and addresses that no longer exist are.

**First-seen dates, link checks, and NSF lookups** carry over from the published `tools.json`.
