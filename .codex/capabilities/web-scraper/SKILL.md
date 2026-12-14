---
name: web-scraper
description: Multi-tier web scraping and page extraction tool (Scrapling -> Crawl4AI -> browser subagent -> optional Apify). Use when you need to fetch live web pages, extract clean Markdown/text, monitor page changes via SQLite content_hash, or scrape JS-rendered sites.
---

# Multi-Tier Web Scraper

Use this local Python tool to fetch and extract web pages into a unified `ScrapeResult` contract (`url`, `source_engine`, `fetched_at`, `status_code`, `title`, `markdown`, `content_hash`, `structured`, `error`) with SQLite change detection.

## Runtime requirements

Use a separate web_scraper_combo checkout with its Python environment activated. Set WEB_SCRAPER_ROOT to that checkout and keep the database outside this repository. If unavailable, use an approved browser or web tool and report any missing change history.

## Tiered Workflow

1. **Tier 1 & 2 — Auto Route (`scrapling` -> `crawl4ai`)**:
   ```powershell
   Push-Location $env:WEB_SCRAPER_ROOT
   python -m scraper_combo.cli fetch "<url>" --db data/scrape.db --json
   Pop-Location
   ```
   - `auto` tries lightweight `scrapling` HTTP/TLS-impersonation first, and automatically escalates to `crawl4ai` (headless Chromium + clean Markdown) if blocked or too short (`< 80` chars).
   - Force a specific engine with `--engine scrapling`, `--engine crawl4ai`, or `--engine scrapling-stealth`.
2. **Tier 3 — Authenticated / Intranet Pages**:
   - If the target requires interactive login, SSO/2FA, or is an internal corporate app, delegate to the built-in `browser` subagent instead of automating credentials in scripts.
3. **Tier 4 — Optional Apify Cloud Fallback**:
   - Only for public high-anti-bot platforms (e.g., Google Maps, social platforms) when `APIFY_TOKEN` is configured via `scraper_combo.engines.apify_engine.fetch_with_apify`.
   - **Security boundary**: Never send internal corporate URLs, credentials, or sensitive query parameters to Apify cloud.
   - The Apify engine sends `run_input` to the Apify cloud and does not validate whether the target or fields are public. Before invoking it, verify the URL and every input field are approved for cloud processing; if the target is internal or uncertain, do not use Apify.
   - Keep `APIFY_TOKEN` private. The current engine places it in the API request URL, so do not expose request URLs or unredacted errors.

## Rules

- Always check `ok` and `error` in the JSON output; never fabricate scraped content if a site returns HTTP 202/403/bot-protection or binary PDF.
- When the target URL is a PDF document rather than an HTML page, download and parse it with PDF tools instead of expecting HTML Markdown output.
