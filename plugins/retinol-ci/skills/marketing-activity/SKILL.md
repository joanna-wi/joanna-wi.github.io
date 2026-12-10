---
name: "marketing-activity"
description: "Build Retinol_Marketing_Activity.xlsx (US retinol marketing of CeraVe, La Roche-Posay, Olay, RoC, The Ordinary across 5 sections) for a chosen timeframe and compare it item by item with the previous version on GitHub."
---

# Retinol marketing activity – collect, build, compare

Produces two files and a short chat summary:
1. `Retinol_Marketing_Activity.xlsx` – US retinol-related marketing activity of five brands, by section and year.
2. `Retinol_Marketing_Activity_Comparison.xlsx` – same grid, showing only what differs from the previous version published at
   `https://github.com/joanna-wi/joanna-wi.github.io/blob/Project-3/Promotion/Retinol_Marketing_Activity.xlsx`.
3. In chat: a concise bullet list of the differences.

Runs in Claude only (claude.ai / desktop app) with Claude in Chrome. Expect 1–2 hours of browsing.

## Scripts

The skill uses two scripts: `scripts/build_workbook.py` and `scripts/compare.py`.
- If they are bundled next to this file, copy them into the working directory.
- Otherwise download them:
  `https://raw.githubusercontent.com/joanna-wi/joanna-wi.github.io/Project-3/plugins/retinol-ci/skills/marketing-activity/scripts/build_workbook.py`
  `https://raw.githubusercontent.com/joanna-wi/joanna-wi.github.io/Project-3/plugins/retinol-ci/skills/marketing-activity/scripts/compare.py`
Python with openpyxl is required (preinstalled in Claude's workspace).

Create a run folder `run/` and keep `progress_notes.md` there. Update it after every account or source group, so an interrupted run can resume.

## Step 1 – Ask for the timeframe

Ask (AskUserQuestion if available): "Which years should the search cover?" Options: "2025–current year (Recommended)", "Current year only", "2024–current year"; free text allowed (e.g. "2024-2026").
- One row per calendar year. The current year is a partial year from 1 January to the collection date.
- Years before 2025 are allowed. Instagram and TikTok scrolling then has to go back further, which takes longer.

## Step 2 – Ask the user to prepare the browser

Tell the user, in one message:
- Install the **Claude in Chrome** extension (Chrome Web Store, "Claude") and connect it to Claude, if not done already.
- In that Chrome profile, log in to **Instagram**, **TikTok** and **Facebook** (Facebook is needed for the Meta Ad Library). YouTube needs no login.
- Keep Chrome open during the run. Claude will pause and ask for help if a CAPTCHA or block appears.
Wait for the user's confirmation. If a `chrome-browser` skill is listed, load it before the first browser step. If Claude in Chrome is unavailable, say so and ask whether to continue with web research only. In that case social cells become "Not assessed – access blocked".

## Step 3 – Collect

### Scope rules
- **Market:** United States. Use US accounts, storefronts, websites and press. The Ordinary has no US social accounts: use its global accounts and add [FLAG: GLOBAL].
- **Retinol inclusion rule:** record an activity only if it explicitly features retinol or a retinol-containing product of the brand (named product, or the word retinol/retinoid in the activity's own content). The product need not be on the product list.
- **Exclusions:** brand-level activity without retinol content (general brand campaigns, sunscreen or cleanser partnerships, ambassador announcements without retinol). Do not record these, even as flags. Exclude routine price promotions (BOGO, % off, retailer sale events).
- **Multi-product activity:** include it if retinol is one of the featured products or claims, and say so (e.g., "retinol one of 4 featured products").
- **Brand campaign with a retinol execution:** record only the retinol execution.
- **Flags** go at the end of the bullet:
  - [FLAG: not a listed product]
  - [FLAG: retinoid, not retinol] – retinal, HPR/Granactive Retinoid, adapalene
  - [FLAG: retinol alternative] – e.g. bakuchiol; include only if the activity references retinol
  - [FLAG: GLOBAL] / [FLAG: NON-US]
- **Activity spanning years:** record it in the year of launch. Repeat it in a later year only if a dated source from that year shows continued or new activity ("continued from YYYY").
- Do not infer sales, market share or spend.

### Products (retinol products in scope; parent company)
| Brand | Products | Parent |
|---|---|---|
| CeraVe | Resurfacing Retinol Serum; Skin Renewing Retinol Serum; Skin Renewing Day Cream | L'Oréal |
| La Roche-Posay | Retinol B3 Pure Retinol Serum; Redermic R Retinol Cream | L'Oréal |
| Olay | Regenerist Retinol24 Night Moisturizer; Regenerist Retinol24 MAX Night Moisturizer; Regenerist Retinol Starter Lotion; Retinol24 Night Smoothing Serum; Retinol24 MAX Night Smoothing Serum | Procter & Gamble |
| RoC | Retinol Correxion Deep Wrinkle Serum; Deep Wrinkle Night Cream; Deep Wrinkle Rich Cream; Deep Wrinkle Filler; Deep Wrinkle Daily Moisturizer SPF 30; Line Smoothing Night Serum Capsules; Line Smoothing Max Hydration Cream; Line Smoothing Triple Serum; Derm Correxion Firming Serum Stick; Derm Correxion Fill + Treat Serum; Derm Correxion Contour Cream | RoC Skincare (independent) |
| The Ordinary | Retinol 0.2% in Squalane; Retinol 0.3% Emulsion; Retinol 0.5% in Squalane; Retinol 1% in Squalane | The Estée Lauder Companies (DECIEM) |

Parent-company sources serve as context, or where they name the brand's retinol activity. Label them as parent-company sources.

### Sections (one row per section per year)
1. **Campaigns** – retinol campaigns: name, launch date, theme/message, retinol products, channels, spokespeople, agency.
2. **Influencer & creator partnerships** – creators (including dermatologist creators) and celebrities promoting retinol or a retinol product: name, platform, date, format, disclosure (#ad, paid partnership tag, #brand_partner, press-reported). Note follower counts only if a dated source states them.
3. **Collaborations** – with brands, companies or organisations: co-branded products or campaigns, retailer-exclusive retinol launches or events, media companies, entertainment IP, non-profits, universities, wearables/tech, patient or consumer organisations.
4. **HCP / dermatologist channel** – AAD or other conference presence with retinol content, product theaters, clinical data presented to HCPs, advisory boards, spokes-dermatologists in brand communications or on product pages, HCP-targeted ads or portals, professional sampling.
5. **Earned media / PR** – awards for retinol products, tier 1–2 editorial coverage, retinol launch press releases, PR events.

**Section boundaries:** record each item once, in its primary section. Elsewhere use a cross-reference item ("see <section>").
- A dermatologist in a paid social partnership goes under Influencer.
- A dermatologist in an advisory, scientific, HCP-facing or spokes role in brand content goes under HCP.
- A celebrity fronting a named campaign goes under Campaigns. Celebrity content outside a named campaign goes under Influencer.
- Professional associations: HCP-facing activity goes under HCP; consumer-facing joint initiatives go under Collaborations.
- Awards and editorial go under Earned media, even when a campaign mentions them.
- Award claims made by the brand ("#1 Most Awarded Retinol") are recorded as brand claims. Verify them against the awarding body where possible.

### Sources (tier order)
- **Tier 1:** syndicated data, peer-reviewed sources.
- **Tier 2:** company press releases and filings, trade media (WWD, Cosmetics Business, Beauty Independent, Happi, Glossy, Beauty Packaging, GCI, Marketing Dive, The Drum, Adweek, Ad Age, PRWeek), established consumer media, owned channels and listed retailers, the Meta Ad Library and conference organiser listings.
- **Tier 3** (label it): creator posts (primary only for the existence and disclosure of the post), paid syndication (e.g., NewsUSA), ad archives (Ads of the World), third-party trackers. Do not use blogs, affiliate content, forums or unattributed aggregators as primary sources.
- Cross-validate campaigns, partnerships, collaborations and awards in ≥2 independent sources where possible.

### Accounts and searches
- **Instagram:** @cerave, @larocheposayusa, @olay, @rocskincare, @theordinary (global).
- **TikTok:** @cerave, @larocheposayus, @olay, @rocskincare, @theordinary (global).
- **YouTube channel search "retinol":** `youtube.com/@CeraVe/search?query=retinol`, `@LaRochePosayUSA`, `channel/UCZ1CQE5_gNdcuvxwcZOahzA` (Olay), `@RoCSkincare`, `@theordinary`.
- **Meta Ad Library** (US, active ads only, so it covers the current year only). The page-ID + keyword filter returns "No ads match"; use exact-phrase searches instead (`search_type=keyword_exact_phrase`): "Retinol24", "Retinol Correxion", "RoC Retinol", "Resurfacing Retinol Serum", "Retinol B3", "Retinol 0.3% Emulsion". Keep only ads run by the brand's page or co-branded "X with <Brand>" (creator/media partnership ads go under Influencer or Collaborations). Exclude affiliate and reseller pages.
- **Facebook pages:** CeraVe and La Roche-Posay US pages are geo-blocked from some countries. Do not rely on them.
- **WebSearch for each brand and year:** "[brand] retinol" plus campaign / partnership / collaboration / ambassador / dermatologist / AAD / award / launch / press release; "AAD [year] [brand] retinol"; "National Retinol Day [year]"; "Allure Best of Beauty [year] retinol"; "[product] award [year]".
- **Retinol screening terms:** `retin` (retinol, retinoid, retinal, retinyl), pro-retinol, Granactive, HPR, adapalene, Correxion, Redermic, Retinol24, Resurfacing Retinol, Retinol B3. Beware false positives such as "secretingredient".

### Browser method (Claude in Chrome; works in the active tab)
- Decline optional cookies. Open one tab for social collection.
- JavaScript calls time out after ~45 s. Start long loops without awaiting them, then poll every ~40 s.
- **Instagram** (profile grid; collect href + img alt; stop when ≥3 of the last 15 alts contain 2 years before the start year or older):
```js
window.__posts=new Map();window.__runScroll=async function(max){window.__done=false;const c=()=>{document.querySelectorAll('a[href*="/p/"],a[href*="/reel/"]').forEach(a=>{const i=a.querySelector('img'),h=a.getAttribute('href');if(!window.__posts.has(h))window.__posts.set(h,{h,alt:i?i.alt:''});});};let last=0,stale=0;for(let k=0;k<max;k++){c();if(stale>1){scrollBy(0,-1200);await new Promise(r=>setTimeout(r,700));}scrollTo(0,document.body.scrollHeight);await new Promise(r=>setTimeout(r,2500));const a=[...window.__posts.values()];if(a.slice(-15).filter(p=>/ (STOP_YEARS)\b/.test(p.alt)).length>=3)break;if(a.length===last){if(++stale>15)break;}else{stale=0;last=a.length;}}c();window.__done=true;};window.__runScroll(600);
```
  Replace `STOP_YEARS` with the years before the start year (e.g., `2024|2023`). Photo alt text reads "Photo by X on Month DD, YYYY". Reels carry the caption but no date: give them the date of the nearest dated neighbour and mark it "~". Collab posts by creators show the creator's handle in the href.
- **TikTok:** same pattern with `a[href*="/video/"]`, plus a 3.5–5.5 s delay. Date = `new Date(Number(BigInt(id)>>32n)*1000)`. Stop when 6 of the last 12 videos are older than the start date. Captions in alt text are cut at ~120 characters, so retinol counts are lower bounds.
- **YouTube:** list the channel-search results. For every result not older than the timeframe, fetch `/watch?v=ID` in-page and read `"publishDate"`, `"title"` and `"shortDescription"`. Keep a video if retin* appears in its title or description and its date is in range. Run as a background async job and poll.
- After each account, record the totals (posts per year, retinol-term posts) and the candidate items in `progress_notes.md`.

### CAPTCHAs, blocks and rate limits
If a CAPTCHA, login wall, "Something went wrong", stalled loading, geo-block or rate limit appears:
1. Stop that source.
2. Save progress notes.
3. Tell the user the site, the issue and exactly what to do (e.g., "solve the slider puzzle in the TikTok tab, then reply 'done'").
4. Wait.

Never bypass CAPTCHAs or use mirrors, caches or unofficial APIs. After two blocks on the same site, offer to: retry later; continue with other sources and mark the cell "Not assessed – access blocked"; or try another account order. Record every block in an access-log source.

## Step 4 – Record and build

Write three JSON files in `run/` (formats are in the docstring of `build_workbook.py`):
- `items.json` – **one item per activity**, not per cell. Each item has: key, brand, section, year, date (ISO), date_precision (exact | approx | month | undated), text (one bullet: names the retinol product or claim; ≤ ~40 words; no source IDs), sources (source keys), flags, uncertainty (Low | Medium | High per the definitions below). A cross-reference is a separate item with `"xref": {"section": "..."}`. Keep ≤5 items per cell; merge minor items of the same type if needed.
- `sources.json` – one row per source, including **search-log rows** (what was searched, result none, exclusions) and **one access-log row**. Fields: key, brand, section, period, source, publisher, date (publication or collection), data_period, url, tier, paywalled (Y/N), second_hand (Y/N), retinol_evidence.
- `config.json` – start_year, end_year, collection_date. `fixed` gives each empty cell, `"<Brand>|<Section>|<Year>"`, its value ("No activity found" or "Not assessed – access blocked") and its search-log source. `legend` lists the legend lines (`{key}` placeholders become [S##]). `legend_sources` lists keys cited only in the legend.

**Uncertainty definitions:**
- Low – cross-validated, tier 1–2 sources.
- Medium – one credible source, not cross-validated.
- High – a single or low-tier source, a brand claim or an estimate.

The cell shows the highest uncertainty of its items.

**Legend lines must cover:** the colours; the [S##] notation; the FLAG notation; the retinol inclusion rule; the section boundaries; the date derivation (TikTok ID >> 32; YouTube publishDate; Instagram nearest-neighbour "~"; Meta "Started running on"); that counts are lower bounds; the partial-year note; "do not infer sales, share or spend"; and the access-log source.

Run `python3 build_workbook.py run Retinol_Marketing_Activity.xlsx`. The script fails if:
- an item or fixed cell cites an unknown source
- a source is unused
- a cell has neither items nor a fixed value

Fix and rerun until it prints OK. Then check that every bullet names a retinol product or claim and that no item appears in two sections.

## Step 5 – Compare with the previous version

1. Download the previous file:
   `curl -sSL -o previous.xlsx "https://raw.githubusercontent.com/joanna-wi/joanna-wi.github.io/Project-3/Promotion/Retinol_Marketing_Activity.xlsx"`. If the download fails, tell the user and deliver only the new file.
2. Run `python3 compare.py match previous.xlsx Retinol_Marketing_Activity.xlsx run/match.json`. Every new item gets a status:
   - MATCHED – same activity in the previous file
   - REVIEW – possible match
   - NEW – unmatched and dated after the previous collection date
   - COVERAGE – unmatched but dated on or before the previous collection date
   - UNDATED – unmatched, no usable date
   - PERIOD_NOT_IN_PREVIOUS – the year is not in the previous file

   Unmatched previous items are listed as NOT_REFOUND.
3. Open `run/match.json`. For every REVIEW item, compare `text` with `previous_text` and set `"decision"` to "matched", "new" or "coverage". For every UNDATED item, decide "new" (activity began after the previous collection date) or "coverage". Spot-check a few MATCHED items with scores of 0.5–0.6.
4. Run `python3 compare.py build Retinol_Marketing_Activity.xlsx run/match.json Retinol_Marketing_Activity_Comparison.xlsx`. The comparison grid shows:
   - years not in the previous file: the full cell (all info)
   - green "[NEW]" bullets: new activity only
   - "No change": the cell has items in either version, but no new activity
   - blank: no items in either version

   Coverage differences and not-re-found items go to `Coverage_Notes`. They are not flagged as new.

## Step 6 – Deliver

Send both xlsx files. Then write in chat, concisely, as lists:
- **New activity since <previous collection date>:** one bullet per NEW item (brand – section – what, date).
- **Years not in the previous file:** a short summary per brand, if any.
- **Coverage differences:** counts only, with a pointer to `Coverage_Notes`.
- **Conflicting information, uncertainty level and assumptions:** 2–4 bullets each.