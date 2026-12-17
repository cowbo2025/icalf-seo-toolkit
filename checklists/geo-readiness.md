# GEO Readiness Checklist (Generative Engine Optimization)

How to make a page more likely to be **cited** by AI search engines
(ChatGPT Search, Perplexity, Google AI Overviews, Claude, Copilot).

GEO is not a replacement for SEO — it is a layer on top. A page that cannot be
crawled or indexed will not be cited.

---

## 1. AI crawler access (8)

| # | Check | Notes |
|---:|---|---|
| 1 | `robots.txt` does not block `GPTBot` / `OAI-SearchBot` | Blocking them removes you from ChatGPT citations |
| 2 | Not blocking `ClaudeBot` / `anthropic-ai` | Claude citations |
| 3 | Not blocking `PerplexityBot` | Perplexity citations |
| 4 | Not blocking `Google-Extended` if you want AI Overviews | Separate from Googlebot |
| 5 | `Bingbot` allowed (Copilot uses Bing index) | |
| 6 | No WAF rule that blocks AI crawler user-agents | Test with `curl -A "GPTBot"` |
| 7 | Rate limits do not return 429 to AI crawlers | Check nginx limits |
| 8 | If blocking is intentional, it is a **deliberate business decision** | Document it |

> Blocking AI crawlers is a legitimate choice (content protection), but it is
> incompatible with being cited. Decide explicitly, do not block by accident.

## 2. Machine-readable context (6)

| # | Check | Notes |
|---:|---|---|
| 9 | `/llms.txt` exists and lists key pages | Emerging convention, low cost |
| 10 | `/llms-full.txt` exists with full site reference | For deeper ingestion |
| 11 | Both files return 200 and are plain text | |
| 12 | `llms.txt` links use absolute URLs | |
| 13 | Site has a clear one-paragraph description of what it does | Used verbatim by models |
| 14 | Contact / company identity is consistent across pages and files | Entity resolution |

## 3. Structure that models can extract (10)

| # | Check | Notes |
|---:|---|---|
| 15 | Each H2 section answers **one question** completely | Models quote self-contained blocks |
| 16 | Key facts are stated as full sentences, not bullet fragments | “X is Y because Z” extracts better than “X: Y” |
| 17 | Numbers include units and date context | “2.4 s TTFB (measured 2026-12)” |
| 18 | Definitions appear near the top of the section | |
| 19 | Tables are real HTML `<table>`, not images | |
| 20 | No critical information only inside images or video | Not extractable |
| 21 | FAQ section with question-form headings | High citation rate |
| 22 | Comparison content uses explicit “A vs B” structure | |
| 23 | Step-by-step instructions are numbered `<ol>` | |
| 24 | Article has `datePublished` and `dateModified` | Freshness signal |

## 4. Entity & authority signals (8)

| # | Check | Notes |
|---:|---|---|
| 25 | `Organization` schema with `name`, `url`, `logo`, `sameAs` | |
| 26 | `sameAs` links to real profiles (GitHub, LinkedIn, X) | Ties brand to entities |
| 27 | Author pages with real bios and credentials | E-E-A-T |
| 28 | Product name spelled consistently everywhere | Entity confusion kills citations |
| 29 | Old brand names documented (`formerly X`) | Captures legacy entity queries |
| 30 | About page states who, where, since when | |
| 31 | No contradictory facts across pages (prices, versions) | Models surface contradictions |
| 32 | External citations link to primary sources | Improves trust scoring |

## 5. Content that gets quoted (8)

| # | Check | Notes |
|---:|---|---|
| 33 | Each page has a 40–60 word summary near the top | Prime citation window |
| 34 | Claims are specific, not vague (“cuts crawl time 38%”, not “much faster”) | |
| 35 | Original data, benchmarks, or screenshots | Models prefer unique sources |
| 36 | Content answers the query in the first 2 paragraphs | |
| 37 | Long pages have a table of contents with anchors | |
| 38 | No content hidden behind JS-only rendering | Crawlers may not execute |
| 39 | Text is in the HTML source (not injected client-side) | |
| 40 | Page loads in < 2.5 s on mobile | Slow pages get truncated |

## 6. Measurement (4)

| # | Check | Notes |
|---:|---|---|
| 41 | Track referrals from `chatgpt.com`, `perplexity.ai`, `copilot.microsoft.com` | Server logs / analytics |
| 42 | Monitor brand mentions in AI answers manually (monthly) | Ask the same 10 questions |
| 43 | Track which pages get cited | Log `Referer` |
| 44 | Compare AI referral traffic vs organic over time | |

---

## Priority order

| Priority | Action | Effort |
|---|---|---|
| 🔴 1 | Unblock AI crawlers (if you want citations) | 5 min |
| 🔴 2 | Add `/llms.txt` + `/llms-full.txt` | 1 hour |
| 🟠 3 | Restructure H2 sections to be self-contained | Per page |
| 🟠 4 | Add Organization + sameAs schema | 30 min |
| 🟡 5 | Add FAQ blocks | Per page |
| 🟡 6 | Add measurement | Ongoing |

> GEO compounds with SEO: pages that rank well and are well-structured get cited
> most. There is no separate “GEO-only” trick that bypasses indexing.
