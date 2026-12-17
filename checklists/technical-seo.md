# Technical SEO Audit Checklist (60 points)

A practical checklist we use before and after site migrations, redesigns and
large content pushes. Grouped by failure mode, ordered by how often it actually
breaks sites.

Score yourself: each item is either **Pass**, **Fail**, or **N/A**.

---

## 1. Crawlability (12)

| # | Check | How to verify |
|---:|---|---|
| 1 | `robots.txt` returns 200 | `curl -I https://site/robots.txt` |
| 2 | `robots.txt` is not blocking CSS/JS needed for rendering | Open robots.txt, cross-check with page `<link>`/`<script>` |
| 3 | `robots.txt` does not list internal API or payment paths | grep for `/api/`, `/payment`, `/admin` |
| 4 | `Sitemap:` directive present in robots.txt | Look for `Sitemap: https://site/sitemap.xml` |
| 5 | `sitemap.xml` returns 200 and parses as XML | `xmllint --noout sitemap.xml` |
| 6 | Every URL in sitemap returns 200 (no 301/404 inside) | Loop and check status codes |
| 7 | Sitemap URL count matches expected page count | Compare with crawl |
| 8 | `lastmod` values are real (not all identical, not in the future) | Inspect a sample |
| 9 | No accidental `noindex` on staging→production copy | grep for `noindex` |
| 10 | No `Disallow: /` in production robots.txt | Read it |
| 11 | Server returns 200 (not 403/503) for Googlebot user-agent | `curl -A "Googlebot" ...` |
| 12 | No IP-based blocking that also blocks crawlers/CDN | Check nginx/firewall rules |

## 2. Indexability (10)

| # | Check | How to verify |
|---:|---|---|
| 13 | Every indexable page has a **self-referencing** canonical | Inspect `<link rel="canonical">` |
| 14 | Canonical uses absolute URL with correct protocol/host | Read a sample |
| 15 | Canonical does not point to a redirect target | Follow the chain |
| 16 | No conflicting signals (canonical vs `noindex`) | Both on same page = bug |
| 17 | `X-Robots-Tag` header not unintentionally set | `curl -I` |
| 18 | Pagination pages not all canonicalised to page 1 (unless intended) | Check `?page=2` |
| 19 | Faceted/filter URLs handled (`noindex` or canonical) | Sample filter URLs |
| 20 | Duplicate host variants resolve (www vs non-www) | One 301s to the other |
| 21 | HTTP → HTTPS redirects in one hop | `curl -I http://site` |
| 22 | Trailing-slash policy consistent | `/page` vs `/page/` |

## 3. Redirects & URL structure (10)

| # | Check | How to verify |
|---:|---|---|
| 23 | No redirect chains longer than 1 hop | `curl -IL` and count |
| 24 | No redirect loops | Same |
| 25 | **301 targets return 200** (the most common migration bug) | Fetch target directly |
| 26 | Old flat URLs (`/page.html`) redirect to their new directory (`/page/`) | Test 10 legacy URLs |
| 27 | Redirects are 301 (permanent), not 302 (temporary) | `curl -I` |
| 28 | URL paths are lowercase, hyphen-separated | Crawl sample |
| 29 | No dates or IDs in URLs that will change | Inspect |
| 30 | No parameter-based duplicates for the same content | Sample |
| 31 | Redirect rules do not intercept verification files | `curl` `/google*.html`, `/BingSiteAuth.xml` |
| 32 | Redirect rules do not intercept POST endpoints (forms, checkout) | `curl -X POST` |

## 4. On-page basics (10)

| # | Check | How to verify |
|---:|---|---|
| 33 | Every page has a unique `<title>` | Crawl + dedupe |
| 34 | Title length ≤ 60 characters (or ≤ 580 px) | Measure |
| 35 | Title does not repeat the brand twice (`Brand Brand`) | grep |
| 36 | Meta description present, 120–158 characters | Measure |
| 37 | Exactly one `<h1>` per page | Count |
| 38 | Heading hierarchy has no skipped levels (h2 → h4) | Inspect |
| 39 | Images have descriptive `alt` (not filename) | Sample |
| 40 | Internal links use descriptive anchors (not “click here”) | Sample |
| 41 | No lorem ipsum, placeholder text, or `TODO` in production | grep |
| 42 | Language attribute set (`<html lang="...">`) | Inspect |

## 5. Structured data (8)

| # | Check | How to verify |
|---:|---|---|
| 43 | JSON-LD is valid (no trailing commas, no unescaped quotes) | Rich Results Test |
| 44 | `@type` values are spelled correctly | Watch for typos like `ContactPoint` |
| 45 | Organization / WebSite schema on homepage | Inspect |
| 46 | Article schema on blog posts with real `datePublished` | Inspect |
| 47 | Product/Offer schema matches visible price | Compare |
| 48 | BreadcrumbList matches visible breadcrumb | Compare |
| 49 | No schema fields that contradict page content | Manual review |
| 50 | Schema URLs are absolute | Inspect |

## 6. International (6)

| # | Check | How to verify |
|---:|---|---|
| 51 | Each language version declares `hreflang` | Inspect `<head>` |
| 52 | `hreflang` values are reciprocal (A points to B, B points to A) | Cross-check |
| 53 | `x-default` present | Inspect |
| 54 | `hreflang` codes are valid (`en`, `zh-CN`, `es-ES`) | Validate |
| 55 | No `hreflang` pointing to 404/redirect URLs | Fetch each |
| 56 | Language versions are not canonicalised to each other | Inspect |

## 7. Performance (4)

| # | Check | How to verify |
|---:|---|---|
| 57 | TTFB < 0.8 s from target market (test from the market, not locally) | `curl -w "%{time_starttransfer}"` |
| 58 | Text compression enabled (`gzip` or `br`) | `curl -H "Accept-Encoding: gzip" -I` |
| 59 | Static assets have long `Cache-Control` | `curl -I /assets/*` |
| 60 | HTTP/2 or HTTP/3 negotiated | `openssl s_client -alpn h2` |

---

## Migration-specific addendum

If you are moving a site, run these **in addition**:

| # | Check | Why |
|---:|---|---|
| M1 | Every old URL returns 301 to a **live 200 page** | A 301 → 404 tells Google the migration target does not exist and drops the URL |
| M2 | Verification files (`google*.html`, `BingSiteAuth.xml`) stay 200 on the **old** domain | Losing them invalidates the property |
| M3 | Old domain 301 rules do not swallow POST endpoints | Forms and checkout break silently |
| M4 | Submit Change of Address (GSC) / Site Move (Bing) **after** M1 passes | Submitting before the targets are live wastes the migration window |
| M5 | Keep the old domain registered and redirecting for ≥ 12 months | Letting it expire resets the migration |

> Real case: a 301 chain pointing to a 404 target for six weeks caused 68 pages
> to sit in “Discovered – currently not indexed”. Fixing the target to return 200
> was the single highest-impact change.
