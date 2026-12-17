# GSC "Not indexed" Troubleshooting Tree

A decision tree for **Google Search Console → Indexing → Pages**.
Built from debugging real migrations, including one where 68 pages sat
unindexed for six weeks.

---

## Step 0 — Start from the right question

Do **not** start with "why is my content bad". Start with:

> **Did Google fetch the URL, and what did it get when it did?**

Open **URL Inspection** → enter the URL → click **TEST LIVE URL**.
The cached block above is *history*; the live test is *now*.

| Live test says | Go to section |
|---|---|
| `Page with redirect` | §1 |
| `Page fetch: Failed: Not found (404)` | §2 |
| `Page can be indexed` but still not indexed | §3 |
| `Blocked by robots.txt` | §4 |
| `Blocked due to access forbidden (403)` | §5 |
| `Soft 404` | §6 |
| `Server error (5xx)` | §7 |
| `Duplicate, Google chose different canonical` | §8 |

---

## §1 Page with redirect

**Meaning**: Google followed a redirect. This is correct when the redirect
target is a live page.

| Check | Action |
|---|---|
| Where does it redirect to? | Read `Redirected to:` in the live test |
| Does that target return 200? | `curl -I <target>` |
| Is the chain 1 hop? | `curl -IL` and count |
| Is the old URL still in the sitemap? | Remove it — sitemaps should list final URLs only |

✅ **Correct state for migrated URLs.** No action needed beyond confirming the
target is 200. Do **not** "Request indexing" on a redirecting URL — Google only
needs the target indexed.

❌ **Wrong when**: the target is 404. That is §2.

---

## §2 Not found (404)

This is the **highest-impact** error in a migration, and the easiest to misread
because GSC shows the *last crawl* date, which may be weeks old.

| Check | Action |
|---|---|
| `Last crawl` date | If old, the block is stale — run **TEST LIVE URL** |
| Live test result | If live test says `Page can be indexed`, the 404 is history |
| Redirect target status | `curl -I` the redirect destination |
| Sitemap | Does the sitemap still list the 404 URL? |

**Root causes and fixes**

| Root cause | Fix |
|---|---|
| 301 points to a URL that does not exist | Make the target return 200, or redirect to the correct page |
| Old flat URLs (`/privacy.html`) not mapped to new ones (`/privacy/`) | Add a rule that maps them **only if the target exists** |
| Content genuinely removed | 410 or 301 to the closest live page |
| Typo in the redirect rule | `curl -IL` and read the location header |

**Real case**: a site 301'd `/privacy.html` → `/privacy.html` on the new domain,
where the new site used `/privacy/`. Every old URL ended on a 404. Google
correctly recorded "Not found (404)" and dropped the URL from the index.
The fix was a single nginx rule mapping `*.html` → `*/` **when the directory
exists**, which moved 68 pages from "not indexed" toward "indexed" within weeks.

---

## §3 Discovered – currently not indexed

**Meaning**: Google knows the URL exists but has not scheduled a crawl.
This is a **crawl budget** problem, not a content-quality problem.

Diagnose in this order:

| # | Check | Signal |
|---:|---|---|
| 1 | How often does Googlebot hit the site per day? | Count in access log. < 10/day on a 100-page site = starved |
| 2 | Are internal links pointing to the page? | Pages reachable only via sitemap get crawled last |
| 3 | Is the site new or recently migrated? | New domains have near-zero crawl budget |
| 4 | TTFB from the crawler's region | Slow responses reduce crawl rate |
| 5 | Are there thousands of low-value URLs? | Each page dilutes the budget |

**Fixes, in order of impact**

| Priority | Fix |
|---|---|
| 🔴 1 | **Earn real external links** — the single strongest lever |
| 🔴 2 | Add ≥ 2 internal links per orphan page (from high-value pages) |
| 🟠 3 | Reduce TTFB (CDN, caching) |
| 🟠 4 | Remove thin/duplicate pages so the budget focuses on real content |
| 🟡 5 | Request indexing manually (5–10/day, short-term only) |

❌ **What does not work**: publishing more pages, changing the publish date,
"updating" content without substantive change.

---

## §4 Blocked by robots.txt

| Check | Action |
|---|---|
| `robots.txt` contains `Disallow` for the path | Read the file |
| Blocked by a wildcard (`/*.json`, `/*?`) | Check patterns |
| Site-wide `Disallow: /` deployed by mistake | Immediate fix |

> Tip: keep robots.txt minimal (`User-agent: *` / `Allow: /` / `Sitemap:`).
> Listing internal paths in robots.txt publicly reveals them. Block sensitive
> paths at the server (403/404 by user-agent) instead.

---

## §5 Blocked due to access forbidden (403)

| Root cause | Fix |
|---|---|
| WAF / firewall blocking Googlebot IPs | Allowlist Google's published IP ranges |
| Geo-blocking | Allow crawler regions |
| IP rate limiting | Raise limits for verified crawlers |
| `.htaccess`/nginx `deny` rule | Check server config |

Verify with `curl -A "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)" -I <url>`.

---

## §6 Soft 404

**Meaning**: the page returns 200 but looks empty or like an error page.

| Cause | Fix |
|---|---|
| "No results" page returning 200 | Return 404/410, or add real content |
| Very thin page (< 100 words of unique content) | Expand or merge into a parent page |
| Content rendered only by JS | Server-render the main content |
| Placeholder / "coming soon" pages | `noindex` until real |

---

## §7 Server error (5xx)

| Check | Action |
|---|---|
| Error rate in server log | Identify the endpoint |
| Timeouts under crawler load | Increase worker/timeout, add caching |
| Memory / CPU exhaustion | Check `uptime`, `free -m` during crawl |
| Database connection pool | Check pool size vs concurrency |

> A handful of 5xx on a large site is usually noise; a sustained rate is a
> crawl-budget killer.

---

## §8 Duplicate / canonical chosen by Google

**Meaning**: Google picked a different canonical than you declared.
Usually benign.

| Check | Action |
|---|---|
| Is the Google-selected canonical a legitimate duplicate? | If yes, no action |
| Does your canonical point to a redirect or 404? | Fix the target |
| Are the pages near-identical? | Consolidate or differentiate |
| Is `hreflang` used for language variants? | Ensure canonical is self-referencing per language |

> Rule: **canonical is a hint, not a directive.** The strongest fix is making
> pages genuinely different.

---

## Weekly routine (10 minutes)

| Metric | Where | Healthy trend |
|---|---|---|
| Indexed pages | Indexing → Pages | Rising |
| Discovered – not indexed | Same | Falling |
| Crawl requests/day | Server access log | Rising |
| Live-test sample (2 URLs) | URL Inspection | All `Page can be indexed` or `Page with redirect` |

If **all four are flat for 4 weeks**, the bottleneck is external authority, not
technical SEO. Stop changing the site and start earning links.
