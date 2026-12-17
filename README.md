# iCalf SEO Toolkit

Free, dependency-light SEO analysis plugins and checklists, maintained by the
team behind **[iCalf SEOTools](https://seotoolsdownload.net)** — an AI SEO & GEO
workbench for Windows.

> 中文站：[iCalf SEOTools 智能工作台](https://seocraftstudio.com)

These plugins are the exact analysis modules shipped inside our desktop app.
They are plain Python 3, use only the standard library, make **no network calls**,
and read **no API keys** — the host application passes the URL and the fetched
HTML to the script, and the script prints a structured report.

## Plugins

| Plugin | What it checks |
|---|---|
| `technical_seo_checker.py` | title length, meta description, canonical, robots meta, hreflang, structured data, headings |
| `keyword_density_analyzer.py` | keyword frequency, distribution across zones, over-optimization warnings |
| `internal_link_analyzer.py` | internal link depth, orphan pages, anchor text diversity, nofollow ratio |
| `image_optimization_analyzer.py` | missing `alt`, oversized images, modern format suggestions, lazy-loading |
| `page_performance_analyzer.py` | render-blocking resources, payload size, request count, inline script weight |
| `content_quality_analyzer.py` | readability, heading hierarchy, content length, paragraph density |
| `plugin_utils.py` | shared helpers imported by the plugins above |

## Usage

Every plugin takes the page URL as the first argument. Plugins that analyse the
DOM take the HTML as the second argument; the host normally fetches the page and
passes it in, but you can pass a local file's content yourself.

```bash
# basic: URL only
python3 plugins/technical_seo_checker.py https://example.com/

# with HTML passed in
python3 plugins/technical_seo_checker.py https://example.com/ "$(cat page.html)"

# keyword analysis: URL, HTML, comma-separated keywords
python3 plugins/keyword_density_analyzer.py https://example.com/ "$(cat page.html)" "seo,technical seo,geo"
```

Output is JSON on stdout. Exit code is `0` on success.

> **Language note**: the human-readable labels inside the reports are in Chinese
> by default — these are the modules shipped inside our desktop app, which
> localizes them at runtime. Field names (`plugin`, `url`, `score`, `issues`,
> `level`, `code`, `message`) are always in English, so the output is still
> machine-parseable. An English-label build will be published in a later release.

> Note: `technical_seo_checker.py` accepts two extra booleans after the HTML —
> `check_images` and `check_forms` (both default to `true`).

## Example output

```json
{
  "plugin": "technical_seo_checker",
  "url": "https://example.com/",
  "score": 82,
  "issues": [
    { "level": "warning", "code": "title_too_long", "message": "Title is 78 characters (recommended <= 60)" },
    { "level": "error",   "code": "missing_canonical", "message": "No canonical tag found" }
  ],
  "info": { "title": "...", "meta_description_length": 142, "h1_count": 1 }
}
```

## Checklists

| File | Description |
|---|---|
| `checklists/technical-seo.md` | 60-point technical SEO audit checklist |
| `checklists/geo-readiness.md` | GEO (Generative Engine Optimization) readiness checklist for AI search citation |
| `checklists/gsc-troubleshooting.md` | Google Search Console "Discovered – currently not indexed" decision tree |

## Why we publish this

We build a desktop SEO workbench that runs site audits, GEO experiments,
Google Search Console / Bing Webmaster analysis and AI-assisted content review
locally on Windows. Along the way we wrote a lot of internal tooling — this repo
is the free, public subset. No signup, no email gate, no telemetry.

## About iCalf SEOTools

- **Platform**: Windows desktop (WPF / .NET 8), local SQLite, no cloud dependency
- **Core features**: full-site & single-page audits, GEO lab, GSC + Bing
  integration, keyword & rank tracking, multi-provider AI (including local GGUF
  models that never send your data out), HTML report export
- **Website**: https://seotoolsdownload.net · https://seocraftstudio.com
- **Free tools**: https://seotoolsdownload.net/tools/
- **Download**: https://seotoolsdownload.net/download/

## Contributing

Issues and pull requests are welcome — especially corrections to the checklists
or edge cases the plugins miss. If a check is outdated, please open an issue with
a minimal HTML sample.

## License

MIT — free for personal and commercial use.
