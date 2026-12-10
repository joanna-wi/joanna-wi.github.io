---
name: "social-media"
description: "Build Social_media.xlsx on retinol content (official brand accounts and UGC) for CeraVe, La Roche-Posay, Olay, RoC and The Ordinary on TikTok, Instagram, YouTube, Facebook and X for a chosen period, then compare it with the previous version on GitHub. Requires Claude in Chrome."
---

# Retinol social media

This skill collects retinol posts by five skincare brands' official accounts and by other users (UGC), and delivers:

1. `Social_media.xlsx` – the new file (sheets: Summary, Paid Posts, CeraVe, La Roche-Posay, Olay, RoC, The Ordinary, Notes & inputs).
2. `Social_media_Comparison.xlsx` – same sheets; only the values that differ from the previous version, as "previous → new".
3. A concise list of differences and the top-3 most-liked posts per platform, in the chat.

Brands, products, platforms, official accounts and searches: `references/scope.md`. How to read each platform: `references/collection_methods.md`. Screening rules: `references/screening_rules.md`. The scripts in `scripts/` (in this skill's folder – call them by their full path) do the screening, build the workbook and compare it; do not rewrite them. Keep all collected data in a `data/` folder in your working directory.

Never upload, commit or push anything to GitHub. The GitHub file is only read.

## Step 0 – Chrome first

Start your first reply with this, in your own words:

> This skill needs the **Claude in Chrome** extension: I'll read TikTok, Instagram, YouTube, Facebook and X in your Chrome. A full run takes several hours of browsing. I'll pause and ask you whenever a site needs a login, a CAPTCHA or another check.

Check that `mcp__claude-in-chrome__*` tools exist (loaded or deferred). If a `chrome-browser` skill is listed, load it. If the tools are missing or cannot reach the browser, stop and tell the user to install or open Claude in Chrome and ask again. Do not substitute WebFetch or other browsers.

## Step 1 – Ask for the period

Ask (AskUserQuestion, with a free-text option) which period to search, e.g. "2025–2026", "2026", "2024–2026", or exact dates. Turn the answer into `start` (1 Jan of the first year unless a date is given) and `end` (31 Dec of the last year, or today if earlier). Say in one line that a year ending today is a partial year. The UGC target is 100 qualifying posts per brand × platform unless the user asks otherwise. Write `data/run.json`:
`{"start": "YYYY-MM-DD", "end": "YYYY-MM-DD", "collected": "<today>", "ugc_target": 100}`

## Step 2 – Logins

Tell the user to log in, in the Chrome window you will use, to **TikTok, Instagram, Facebook and X** (YouTube works without login), and to reply "done". Then open each site in your own tab group and check you are logged in (profile icon present, no login wall). If any site shows a login wall, CAPTCHA, consent screen or region notice, name the site and what to do, and wait.

## Step 3 – Plan

Create a task list: "Official accounts – <platform>" × 5, "UGC – <platform>" × 5, "Image-text check", "Build workbook", "Compare with GitHub version", "Check and deliver". Keep `data/PROGRESS.md` updated after each brand × platform.

## Step 4 – Official accounts

For each platform and brand (accounts in `references/scope.md`; methods in `references/collection_methods.md`):
- Record in `data/accounts.json`: account used, followers (exact for TikTok/Instagram, as displayed elsewhere), precision, the number of **English** posts per calendar year inside the period (`"posts": {"2025": n, "2026": n}`), and a note (global account, suspended, no posts, region issue …).
- Write every English post that mentions "retinol" (caption, hashtags, on-screen text, TikTok captions, YouTube title/description) to `data/official_posts.jsonl` with the fields listed at the top of `scripts/prepare_rows.py` (include `account`). Retinal/retinoid-only posts are not retinol posts.

## Step 5 – UGC

For each brand × platform, run the searches in `references/scope.md` and append every result you open, in rank order, to `data/ugc_candidates.jsonl` (rank, query, caption, transcript, author name/handle/bio, audio/text language, platform paid label, likes, comments). Skip the brands' own accounts. Then run:

```bash
python3 scripts/prepare_rows.py data
```

It applies `references/screening_rules.md` (product rule, co-mentions, @grok, language, paid/organic, author type, topic) and keeps the top `ugc_target` qualifying posts per brand × platform. For any brand × platform below target, search further (more queries, more scrolling, the other result tab) and re-run, until the target is met or the platform returns nothing new. Facebook: collect what search returns, no top-up. Check a sample of 10 kept and 10 dropped posts by reading them; fix the input fields (not the rules) if something was read wrongly.

## Step 6 – Image-text check

For every kept Instagram, TikTok and YouTube post (official and UGC), look at the first image or cover in contact sheets (method in `collection_methods.md`). Set `image_text_non_english: true` on posts whose image text is mainly non-English, then re-run `prepare_rows.py` (and top up again if a cell fell below target).

## Step 7 – Build

Write `data/notes.json`: a list of short notes on this run's limitations (access blocks, throttled platforms, engagement not refreshed, shortfalls, posts that could not be opened). Then:

```bash
python3 scripts/build_workbook.py data Social_media.xlsx
```

Load the `xlsx` skill and run its `recalc.py` on `Social_media.xlsx`; fix anything it reports until there are zero errors. Open the Summary values (`openpyxl`, `data_only=True`) and spot-check three cells against the brand sheets.

## Step 8 – Compare with the previous version on GitHub

Download (read only):

```bash
curl -sSL -o previous_Social_media.xlsx "https://raw.githubusercontent.com/joanna-wi/joanna-wi.github.io/Project-3/Promotion/Social_media.xlsx"
```

(Web page: https://github.com/joanna-wi/joanna-wi.github.io/blob/Project-3/Promotion/Social_media.xlsx.) If the download fails or the file is not an xlsx, tell the user and ask for the file. Then:

```bash
python3 scripts/compare.py previous_Social_media.xlsx Social_media.xlsx Social_media_Comparison.xlsx summary.md
```

`compare.py` matches posts by URL and Summary rows by platform + metric, so it works even if the previous file has a different period or layout; it says so at the top of `summary.md` when the periods differ.

## Step 9 – Deliver

Send `Social_media.xlsx` and `Social_media_Comparison.xlsx` with SendUserFile. In the chat, in the user's language, give:

1. **Differences by platform** (from `summary.md`): for each platform, official – retinol posts, share of retinol posts, max likes, max comments; UGC – retinol posts, max likes, max comments, % paid and % gifted (change in percentage points). Use "previous → new (change)".
2. **Top 3 most-liked posts** per platform, official and UGC (tables from `summary.md`): platform, creator, organic/paid, topic, product (if mentioned), date posted, URL.
3. Brief bullets: conflicting information, uncertainty level (high/medium/low with the reason), assumptions (period, partial year, targets not met, platforms limited).

Do not describe the steps you took.
