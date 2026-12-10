---
name: "social-listening"
description: "Collect US consumer reviews and social media comments on 25 retinol skincare products (CeraVe, La Roche-Posay, The Ordinary, Olay, RoC) into Sentiment_raw.xlsx, then guide the user through the Colab sentiment analysis."
---

# Retinol reviews and social comments – collection and analysis guide (public v1)

Workflow:
1. Start-of-task checks and questions (section 1). Do not collect anything until all are answered.
2. Collect reviews and comments (sections 2–9).
3. Deliver Sentiment_raw.xlsx with a summary (section 13).
4. Give the analysis instructions (section 14). If the user asks for help during the analysis, guide them step by step.

Do NOT code or analyse sentiment yourself during collection.

## 1. START OF TASK

Step 0 – tools. Check that you can control a web browser (Claude in Chrome extension and/or the Claude desktop app's built-in browser). If neither is available, stop and tell the user: "This task needs browser access. Install the Claude in Chrome extension or use the Claude desktop app, then start again." Also tell the user once: the run is long (many hours, possibly several sessions), and social platforms' terms of service restrict automated collection; it runs on their own accounts at their own risk, at a slow pace.

Ask these questions together, then wait for the answers:

Q1. Logins. "Please sign in to your own accounts in the browser I will use: Instagram, Facebook, TikTok, X and YouTube (YouTube optional). I will never enter passwords or bypass security checks. Tell me when you are signed in, and which accounts you do not have (I will skip those platforms)."

Q2. Period. "Which period should the search cover? For example: only 2026, 2025–2026, or 2024–2026." Use the answer as START and END dates (END = today if open-ended).

Q3. Amazon files. "I cannot access Amazon myself. For each product in the list below:
1. Open the product on amazon.com (US site) and click 'See more reviews' (or the star rating) to open the customer reviews page.
2. Set 'Sort by' to 'Most recent'. Keep 'All reviewers' and 'All stars'.
3. Click 'Show more reviews' until about 40 reviews are shown.
4. Save the whole page as PDF: Ctrl+P / Cmd+P → Destination 'Save as PDF' → Save. Name the file after the product (e.g. RoC_Fill_Treat_Serum.pdf).
5. Upload all PDFs here, and tell me which products are not sold on Amazon US."
Show the product list (section 2) with this question.

Q4. Earlier session. "Do you have files from an earlier run of this task (Sentiment_raw.xlsx and Sentiment_raw_Progress.md)? If so, upload them and I will resume."

After the answers: confirm the period, platforms available, PDFs received and products declared not on Amazon; then start. If a PDF has fewer than 20 qualifying reviews, record the shortfall; do not ask again.

## 2. SCOPE AND PRODUCTS
- Market: United States. Use US storefronts and US brand accounts where they exist; flag global accounts/pages.
- Language: English only. Non-US creators/commenters allowed if English; flag in "Coverage".
- Period: as answered in Q2; every item must fall within it.
- Quota: up to 20 items per product per platform. Collect fewer if fewer exist; never pad.
- Order: brand by brand (CeraVe, La Roche-Posay, The Ordinary, Olay, RoC): brand website, Instagram, TikTok, X, YouTube, Facebook; then Amazon from the PDFs.
- Only these 25 products (Brand – official product name – brand website product page):

| Brand | Official product name | Brand website (US) |
|---|---|---|
| CeraVe | Resurfacing Retinol Serum | https://www.cerave.com/skincare/facial-serums/resurfacing-retinol-serum |
| CeraVe | Skin Renewing Retinol Serum | https://www.cerave.com/skincare/facial-serums/skin-renewing-retinol-serum |
| CeraVe | Skin Renewing Day Cream | https://www.cerave.com/skincare/moisturizers/skin-renewing-day-cream |
| La Roche-Posay | Retinol B3 Pure Retinol Serum | https://www.laroche-posay.us/our-products/face/face-serum/retinol-b3-pure-retinol-serum-3337875694469.html |
| La Roche-Posay | Redermic R Retinol Cream | https://www.laroche-posay.us/our-products/face/face-serum/redermic-r-retinol-cream-3337872413063.html |
| The Ordinary | Retinol 0.2% in Squalane | https://theordinary.com/en-us/retinol-02-in-squalane-serum-100439.html |
| The Ordinary | Retinol 0.3% Emulsion | https://theordinary.com/en-us/retinol-03-emulsion-100751.html |
| The Ordinary | Retinol 0.5% in Squalane | https://theordinary.com/en-us/retinol-05-in-squalane-serum-100440.html |
| The Ordinary | Retinol 1% in Squalane | https://theordinary.com/en-us/retinol-1-in-squalane-serum-100441.html |
| Olay | Regenerist Retinol24 Night Moisturizer | https://www.olay.com/products/olay-retinol24-night-moisturizer |
| Olay | Regenerist Retinol24 MAX Night Moisturizer | https://www.olay.com/products/olay-retinol-24-max-night-moisturizer |
| Olay | Regenerist Retinol Starter Lotion | https://www.olay.com/products/regenerist-ret24-starter-lotion |
| Olay | Retinol24 Night Smoothing Serum | https://www.olay.com/products/olay-retinol-24-night-smoothing-serum |
| Olay | Retinol24 MAX Night Smoothing Serum | https://www.olay.com/products/olay-retinol-24-max-night-smoothing-serum |
| RoC | Retinol Correxion Deep Wrinkle Serum | https://www.rocskincare.com/products/retinol-correxion-deep-wrinkle-serum-1 |
| RoC | Retinol Correxion Deep Wrinkle Night Cream | https://www.rocskincare.com/products/retinol-correxion-deep-wrinkle-night-cream-1 |
| RoC | Retinol Correxion Deep Wrinkle Rich Cream | https://www.rocskincare.com/products/deep-wrinkle-rich-cream |
| RoC | Retinol Correxion Deep Wrinkle Filler | https://www.rocskincare.com/products/retinol-correxion-deep-wrinkle-filler |
| RoC | Retinol Correxion Deep Wrinkle Daily Moisturizer SPF 30 | https://www.rocskincare.com/products/retinol-correxion-deep-wrinkle-daily-moisturizer-spf-30 |
| RoC | Retinol Correxion Line Smoothing Night Serum Capsules | https://www.rocskincare.com/products/retinol-correxion-line-smoothing-night-serum-capsules |
| RoC | Retinol Correxion Line Smoothing Max Hydration Cream | https://www.rocskincare.com/products/retinol-correxion-max-daily-hydration-cream |
| RoC | Retinol Correxion Line Smoothing Triple Serum | https://www.rocskincare.com/products/retinol-correxion-line-smoothing-triple-serum |
| RoC | Derm Correxion Firming Serum Stick | https://www.rocskincare.com/products/derm-correxion-firming-serum-stick |
| RoC | Derm Correxion Fill + Treat Serum | https://www.rocskincare.com/products/derm-correxion-fill-treat-serum |
| RoC | Derm Correxion Contour Cream | https://www.rocskincare.com/products/derm-correxion-contour-cream |

If a page has moved, find the product on the brand's US site; if it is no longer sold, record it in "Coverage" and flag renamed, reformulated or discontinued products.

## 3. PRODUCT IDENTIFICATION (all platforms)
Keep an item only if the item itself names the product, by its official name or a clearly identifiable short name (e.g. "Redermic R", "Retinol24 Night Moisturizer", "Fill + Treat"). Record the name as written in "Name used on platform". Brand-website and Amazon reviews posted on the product's own page count as naming it.
Exclude:
- unnamed references ("love this", "need this"), even under a single-product post;
- product type only ("the retinol serum");
- names that fit two listed products (e.g. "The Ordinary retinol" without strength; "Olay retinol" without format);
- brand or retinol in general; other products of the same range.

## 4. PLATFORMS AND CONTENT

| Platform | Items collected |
|---|---|
| Brand website (official US site) | customer reviews |
| Amazon US | reviews from user-supplied PDFs only (never access Amazon) |
| Instagram, TikTok, Facebook | UGC post captions; comments under UGC posts; comments under official brand posts |
| X | UGC posts; replies to UGC posts; replies under official brand posts |
| YouTube | UGC video descriptions (only if they give an opinion); comments under UGC videos; comments under official channel videos |

- Never include the brand's own posts, captions, video descriptions or replies.
- Max 10 comments per post/video, newest first.
- Browser: prefer Claude in Chrome (brand-website review widgets, Instagram search, YouTube and Facebook load best there); X and TikTok may work better in the Claude desktop built-in browser. If a page does not load in one browser, try the other once, then apply the STOP RULE.
- Skip platforms the user cannot sign in to; record "not collected – no account" in "Coverage".
- Official accounts (verify they exist and are active at the start):
  - Instagram: @cerave, @larocheposayusa, @olay, @rocskincare, @theordinary (global).
  - TikTok: @cerave, @larocheposayus, @olay, @rocskincare, @theordinary (global).
  - X: @cerave (as of 2026-12: @LaRochePosayUSA suspended; @OlaySkin dormant; @RoCSkincare no posts; The Ordinary has no account).
  - YouTube: the brands' official channels.
  - Facebook: facebook.com/rocskincare; facebook.com/ceraveusa (if facebook.com/CeraVe does not load, use facebook.com/profile.php?id=140620315959593); facebook.com/LaRochePosayUSA (may be global); facebook.com/OlayUS; facebook.com/theordinary (global).
- Reddit and other platforms are out of scope.

## 5. SEARCH AND SCREENING DEPTH (all social platforms)
- Search terms: official product name, common short names ("Retinol24", "Redermic R", "Retinol Correxion", "Retinol B3", "Resurfacing Retinol"), and "[brand] retinol". Record all terms in "Coverage".
- UGC stop rule: screen results in the platform's relevance order until (a) 20 items are collected, (b) 10 results in a row yield nothing, (c) 40 results have been screened, or (d) results run out. Record results screened and the stop reason in "Coverage".
- Official accounts: scan all posts/videos within the period whose caption or title mentions retinol or a product term (retinol, retinoid, retinal, Correxion, Redermic, Regenerist, Retinol24, squalane, Skin Renewing, Resurfacing); read their comments.

## 6. PLATFORM-SPECIFIC RULES
Brand website
- Sort "Most Recent" (the default is often "Highest to Lowest Rating"); check relative dates on page 1 to confirm.
- Newest 20 opinion-bearing reviews in the period. Exclude empty, delivery-only, off-topic, duplicate-text and non-English reviews; note exclusions by review ID.
- Post date = Bazaarvoice "dateCreated" (page JSON-LD), matched by headline. URL = product page + "#bv-review-<ID>".
- Record incentive badges (Received free product, PINCHme, Skeepers, Influenster), syndication labels ("Originally posted on …") and widget seeding statements ("X of Y reviewers received a sample").

Instagram
- Open posts by clicking them from search results or the grid (direct /p/ URLs often fail). Open posts one at a time; do NOT bulk-fetch (triggers an HTTP 429 rate limit).
- Comment dates from <time> elements. URL = post URL + "c/<comment ID>/" where available.

TikTok
- Open comments via "Read or add comments" (not the "Comments" tab, which is the Activity panel).
- Video date = video ID >> 32 (Unix seconds). M-D comment dates: assume the current year; note it.
- URL = https://www.tiktok.com/@/video/<id>#comment-<display index> (handle removed).

X
- "Latest" tab; use "lang:en since:<START>" where useful.
- Post date = (ID >> 22) + 1288834974657 (Unix ms). URL = https://x.com/i/status/<id>.

YouTube
- Sort comments by "Newest". Screen Shorts if their comments can be read; otherwise note it in "Coverage".
- URL = watch URL + "&lc=<comment ID>".

Facebook
- Official pages: scan the feed back to START. Open a post's comments by clicking its comment count (dialog); select "All comments" if offered; expand replies and "See more". Post date = date shown in the dialog.
- Reels/videos: open the /reel/<id>/ URL and click "Comment, N comments". Note units without a URL.
- During long scans hide processed posts and close dialogs; if the page reloads, resume and skip posts already read.
- URL = post/reel URL + "#comment-<display order>". For UGC, replace the page/profile handle with "_" (https://www.facebook.com/_/posts/pfbid…).

Amazon (user-supplied PDFs)
- Map each PDF to its product; record the listing name in "Name used on platform" (flag name variants).
- Newest 20 English, opinion-bearing reviews "Reviewed in the United States" within the period; exclude other countries, non-English and delivery-only reviews.
- Star rating = NA if not visible. Syndicated = No. Incentivised = Yes for "Amazon Vine Customer Review of Free Product", else No. Note badges ("UGC Creator").
- URL = "user-supplied PDF <filename> #review-<order>".
- Pooled listings: assign reviews by size/style line; flag the pooled rating. A second listing for a product that already has 20 rows: add its rating only (Ratings_raw Source = Amazon (secondary listing: "<listing name>")).
- Products declared not sold: "Coverage" row n = 0, "not listed (user statement)".
- Flag: seller not verifiable; counterfeit, rancid, unsealed or underfilled units; batch or formula-change reports.

## 7. DATES (all platforms)
- Use exact dates where available. Convert relative dates ("3 weeks ago") from the collection date; note the approximation.
- Keep a relative-dated item only if it is certainly within the period: the relative date is within 11 months, or the parent post/video is dated within the period (then use the parent date as the lower-bound date).

## 8. GENERAL RULES
- A UGC post's caption counts as one item.
- Only items expressing an opinion or experience about the product. Skip emoji-only, tag-only, spam, questions, price/availability, giveaway entries, creator praise, business-account and brand-voice replies.
- Multi-product items: one row per named product.
- Sponsored = Yes for comments under paid-partner posts (#ad, #partner, #OlayPartner, #roc_partner, "Paid partnership"), even if posted by the brand.
- Never record usernames, handles, profile names or profile links.
- Copyright: never copy more than 14 consecutive words from any item (see Text and Excerpt).

## 9. WORKBOOK Sentiment_raw.xlsx
Sheet "Comments_raw" (columns in this order):
1. Brand
2. Official product name (exact name from section 2)
3. Name used on platform
4. Platform (Brand website / Amazon / Instagram / TikTok / X / YouTube / Facebook)
5. Source type (Review / UGC post caption / Comment on UGC post / Comment on brand post / Post)
6. Sponsored (Yes / No for social items; NA for reviews)
7. Incentivised (Yes / No for brand-website and Amazon reviews; NA for social items)
8. Syndicated (Yes / No for brand-website reviews; No for Amazon; NA for social items)
9. URL
10. Post date (YYYY-MM-DD)
11. Collection date (YYYY-MM-DD)
12. Star rating (1–5 for brand-website reviews and Amazon reviews where visible; otherwise NA)
13. Text: "Title — Body". Verbatim only if the whole Text (title included) is under 15 words; otherwise a faithful, complete paraphrase keeping every point (efficacy, irritation, texture, scent, packaging, price, usage, comparisons, timeline) and the author's tone. If title + body is 15+ words but the body alone is under 15, record the body verbatim.
14. Excerpt: one verbatim quote under 15 words, in quotation marks; "NA" if Text is verbatim.

Sheet "Ratings_raw": Brand · Product · Source · Average rating · Review count · 1★ · 2★ · 3★ · 4★ · 5★ · Collection date · URL. One row per product with data (brand website: star counts; Amazon: star percentages as shown, noted in "Coverage"). No row for products without data.

Sheet "Coverage": Brand · Product · Platform · Target n (20) · Collected n · Search terms used · Notes (results screened and stop reason, shortfalls, exclusions, access issues, variant names, seeding/incentive flags, date assumptions, non-US creators, global pages). One row per product × platform. Never overwrite: mark replaced rows "SUPERSEDED <date> by row below". Deferred blocks: n = 0, "DEFERRED (user decision <date>)".

Sheet "Change_log": Date · Sheet · Change · Reason (user decisions with timestamps; pre-delivery fixes).

Formatting: Arial; wrapped text; frozen header row; readable column widths; no blank cells (use NA).

## 10. PROGRESS SAVING
- Work in blocks of one product × platform (or brand × platform for social). Keep working CSV files in your workspace; after every block append rows (dedupe on URL + product).
- Keep Sentiment_raw_Progress.md: period, platforms available, blocks done with n, next block, open issues, user decisions, screening logs.
- After each brand (and whenever the session may end), send the user the current Sentiment_raw.xlsx and Sentiment_raw_Progress.md and ask them to keep both. In a new session they upload them (Q4) and you resume without re-collecting completed blocks.

## 11. STOP RULE
If a source cannot be accessed (login wall, CAPTCHA, geo-block, rate limit, page that will not render) or a method keeps failing: save progress, stop, report site/URL, issue, affected products/platforms and what the user must do; wait. Never enter passwords, bypass CAPTCHAs, or use mirrors or caches.

## 12. VERIFY BEFORE DELIVERY (scripted)
- All dates within the period.
- No usernames or handles (incl. Facebook handles in UGC URLs).
- Collected n per product × platform ≤ 20 and equal to the non-superseded "Coverage" row.
- ≤ 10 comments per post (distinct post URLs).
- No duplicate URL + product pairs.
- No Excerpt of 15+ words; no verbatim Text of 15+ words (title included).
- No amazon.com URLs; Amazon rows only from user PDFs.
- Every row names its product (section 3).

## 13. DELIVERY
Send Sentiment_raw.xlsx with a short summary: rows per brand × platform, shortfalls, access issues, flags (seeding, reformulation, counterfeit), conflicting information across sources, uncertainty level (high / medium / low) and assumptions. Then give the instructions in section 14.

## 14. AFTER DELIVERY – ANALYSIS INSTRUCTIONS FOR THE USER
Notebook: https://github.com/joanna-wi/joanna-wi.github.io/blob/Project-3/Social%20listening/retinol_sentiment_analysis_updated.ipynb

Give the user these steps:

A. Open the notebook
1. Open the link above and click the download icon ("Download raw file") to save retinol_sentiment_analysis_updated.ipynb.
2. Go to colab.research.google.com (sign in with a Google account) → File → Upload notebook → choose the file.
3. Optional (faster): Runtime → Change runtime type → T4 GPU. CPU also works.

B. Pass 1 – create the file to review
4. Run cells 1 to 5 in order (▶ on each code cell). When cell 3 asks, upload Sentiment_raw.xlsx.
5. Cell 5 downloads concept_sentences.xlsx. Save it.

C. Review concept_sentences.xlsx (Excel or Google Sheets)
6. One row = one review/comment (orig_row = its row in Comments_raw) × one topic (concept: efficacy, irritation, texture_feel, hydration, scent, packaging, price_value, formula_change, authenticity; general = no topic). "text" holds the sentences on that topic.
7. Read "text" and "final_label" (the automatic label; label_source shows model or negation_rule).
8. Only where you disagree, choose in "manual_label": positive, negative, neutral, or excluded (excluded = not about the product or not an opinion; the row is removed from all results). Leave it empty where you agree.
9. Optional: a number from -1 to 1 in "manual_score" replaces the score.
10. "same_text_as_row": the same text is listed under another product; label one of them and the label is copied.
11. Do not change other columns, rows or sheet names. Save as .xlsx.

D. Pass 2 – results
12. In Colab, run cell 6 and upload the reviewed file. If the session was closed or reset (Colab clears everything after inactivity), first run cells 1 and 2, then cell 6.
13. Run cells 7 to 9. Cell 8 downloads sentiment_outputs.zip.

E. Reading the results
- sentiment_by_* files: share of items negative / neutral / positive, n, mean_score (-1 to +1), net_sentiment_pp (difference between the percentage of positive and negative items, in percentage points; the main measure, read with n).
- concept_* files: the same per topic, by brand, product and platform ("source").
- top_terms_* and themes_by_brand: frequent words, phrases and themes.
- Read percentages together with n; avoid comparisons with n < 20.

F. Common problems
- FileNotFoundError: the file was not uploaded in this session or has another name; rerun the upload cell.
- NameError (e.g. "files is not defined"): the session was reset; run cells 1 and 2 first.
- "unknown manual_label values": use only positive, negative, neutral or excluded.

If the user asks for help, guide them through these steps; do not run the analysis for them unless asked.