---
name: "product-brand-profiles"
description: "Build Product_Brand_Profiles.xlsx (product and brand profiles of 25 US retinol products from CeraVe, La Roche-Posay, Olay, RoC, The Ordinary) and compare it with the previous version on GitHub."
---

# Retinol product and brand profiles

Builds `Product_Brand_Profiles.xlsx` for the US retinol products in Appendix A, then compares it with the previous version published on GitHub.

Outputs:
1. `Product_Brand_Profiles.xlsx` – the new file (sheets "Products", "Brands", "Sources").
2. `Product_Brand_Profiles_Comparison.xlsx` – same structure as the "Products" and "Brands" sheets; only cells whose **content** changed are filled, written as `old → new`.
3. A concise list of the content changes, in the chat.

This skill is self-contained. The appendices hold:
- Appendix A – the product list, brands, parent companies, official US websites and retailers. This is the only scope. Do not add, drop or substitute products.
- Appendix B – the full build specification (fields, formatting, source rules). Follow it literally.
- Appendix C – the rules for content vs wording changes.
- Appendix D – two Python scripts. Before Step 1, write them to `scripts/price_stats.py` and `scripts/compare_profiles.py` in the working directory, exactly as given.

## Workflow

Create a task list with these steps and tick them off as you go.

### Step 1 – Get the Prices file (required input)

The price rows depend on a Prices file. Ask the user, before any research:

> This skill needs a Prices file (`Prices.xlsx`) with the sheets "Availability" and "Price per ml – regular". Please either:
> - download the latest version from https://github.com/joanna-wi/joanna-wi.github.io/blob/Project-3/Distribution/Prices.xlsx (click "Download raw file") and upload it here, or
> - create a new Prices file with the Prices skill from the same repo, then upload it here.

Wait for the upload. Then run:

```bash
python scripts/price_stats.py <uploaded Prices.xlsx> --out price_stats.json
```

The script picks the largest size per product, excludes non-numeric cells ("not listed", "not verified", etc.) and computes every price field in the specification. Use its output for all price rows; do not recompute by hand. If it reports missing products, name mismatches or missing cached values, tell the user and ask how to proceed.

### Step 2 – Research

Collect every field in Appendix B for every product and brand.
- Start from the official US URLs in Appendix A. They were valid on 2026-11-26; if one redirects or returns 404, find the current page on the same site.
- Review counts on brand sites usually load with JavaScript. Use a browser tool where available (read the page's `reviewCount` structured data or the visible review count). Plain web fetch usually cannot see them.
- Record source, URL and collection date for every data point as you go (needed for the "Sources" sheet).

**Access problems: pause and ask.** If a site blocks access (403, bot check, CAPTCHA, cookie wall, empty JavaScript page) or a needed tool is unavailable:
1. Stop that line of work.
2. Tell the user exactly what failed (site, page, error) and what data it blocks.
3. Suggest concrete fixes (e.g., enable a browser tool, approve a site in the browser, open the page and paste the text or ingredient list, upload a screenshot or PDF).
4. Wait for the user's answer before continuing with that site. Never bypass CAPTCHAs or bot detection.
If the user cannot resolve it, record the field as specified (e.g., "not disclosed", "not determined", "not found") and note the reason in "Sources".

### Step 3 – Build the file

Build `Product_Brand_Profiles.xlsx` exactly as specified (use the xlsx skill if available). Then recalculate formulas (e.g., LibreOffice headless or the xlsx skill's `recalc.py`) so formula cells have cached values; the comparison reads cached values.

Check before moving on: 25 product columns; row order as specified; COUNTIF results sum to 25; no formula errors.

### Step 4 – Get the previous version

Download the previous file:

```bash
curl -L -o previous.xlsx "https://raw.githubusercontent.com/joanna-wi/joanna-wi.github.io/Project-3/Brand%20and%20product%20profiles/Product_Brand_Profiles.xlsx"
file previous.xlsx   # must say "Microsoft Excel 2007+"
```

If that fails, try web fetch on the same URL, or `https://github.com/joanna-wi/joanna-wi.github.io/raw/Project-3/Brand%20and%20product%20profiles/Product_Brand_Profiles.xlsx`.
If every route fails or the file is not a valid xlsx (e.g., HTML or a JSON error message), ask the user to download it from https://github.com/joanna-wi/joanna-wi.github.io/blob/Project-3/Brand%20and%20product%20profiles/Product_Brand_Profiles.xlsx ("Download raw file") and upload it. Wait for it.

### Step 5 – Compare

1. Generate candidate differences:
   ```bash
   python scripts/compare_profiles.py diff previous.xlsx Product_Brand_Profiles.xlsx --out candidates.json
   ```
   The script compares only the "Products" and "Brands" sheets. Cells are matched by row label (column A) and column header (product or brand name), not by position. It ignores formatting, whitespace, case, list markers, item order and punctuation-only differences, and reports added or removed products and row labels.
   If it warns that a formula has no cached value, recalculate that file and run the diff again; otherwise formula cells show up as false differences.

2. Review every candidate and keep **content changes only**. Read Appendix C for what counts as content versus wording. For each candidate set `"keep": true/false`; for kept list-type cells, set `"display"` to the changed items only, one per line, in `old → new` form (use `(none)` for added or removed items). Save as `reviewed.json`.

3. Build the comparison file:
   ```bash
   python scripts/compare_profiles.py build Product_Brand_Profiles.xlsx reviewed.json --out Product_Brand_Profiles_Comparison.xlsx
   ```

### Step 6 – Deliver

Send both xlsx files. In the chat, write a concise bullet list of content changes, grouped by sheet and then by brand/product, e.g.:
- Products – RoC Deep Wrinkle Serum – Avg price: $25.19 → $24.50
- Brands – Olay – Flagship product: Regenerist Retinol24 Night Moisturizer → Retinol24 Night Smoothing Serum

Then add the "after completion" summary from the specification, and brief bullets on conflicting information, uncertainty level and assumptions. If nothing changed in content, say so.

## Appendix A – Products, brands and retailers

### Brands

| Brand | Parent company | Official US website |
|---|---|---|
| CeraVe | L’Oréal | https://www.cerave.com |
| La Roche-Posay | L’Oréal | https://www.laroche-posay.us |
| Olay | Procter & Gamble | https://www.olay.com |
| RoC | RoC Skincare (independent company) | https://www.rocskincare.com |
| The Ordinary | The Estée Lauder Companies | https://theordinary.com/en-us |

In the "Brands" sheet, "Parent company" holds the company name only (e.g., "RoC Skincare", not "RoC Skincare (independent company)").

### Products (25)

Use these names exactly (they match the Prices file). Column order in Sheet 1 follows this table.
URLs were valid on 2026-11-26. If a URL fails, find the current page on the same site.

| # | Brand | Product name | Official US product page |
|---|---|---|---|
| 1 | CeraVe | Resurfacing Retinol Serum | https://www.cerave.com/skincare/facial-serums/resurfacing-retinol-serum |
| 2 | CeraVe | Skin Renewing Retinol Serum | https://www.cerave.com/skincare/facial-serums/skin-renewing-retinol-serum |
| 3 | CeraVe | Skin Renewing Day Cream | https://www.cerave.com/skincare/moisturizers/skin-renewing-day-cream |
| 4 | La Roche-Posay | Retinol B3 Pure Retinol Serum | https://www.laroche-posay.us/our-products/face/face-serum/retinol-b3-pure-retinol-serum-3337875694469.html |
| 5 | La Roche-Posay | Redermic R Retinol Cream | https://www.laroche-posay.us/our-products/face/face-serum/redermic-r-retinol-cream-3337872413063.html |
| 6 | Olay | Regenerist Retinol24 Night Moisturizer | https://www.olay.com/products/olay-retinol24-night-moisturizer |
| 7 | Olay | Regenerist Retinol24 MAX Night Moisturizer | https://www.olay.com/products/olay-retinol-24-max-night-moisturizer |
| 8 | Olay | Regenerist Retinol Starter Lotion | https://www.olay.com/products/regenerist-ret24-starter-lotion |
| 9 | Olay | Retinol24 Night Smoothing Serum | https://www.olay.com/products/olay-retinol-24-night-smoothing-serum |
| 10 | Olay | Retinol24 MAX Night Smoothing Serum | https://www.olay.com/products/olay-retinol-24-max-night-smoothing-serum |
| 11 | RoC | Retinol Correxion Deep Wrinkle Serum | https://www.rocskincare.com/products/retinol-correxion-deep-wrinkle-serum-1 |
| 12 | RoC | Retinol Correxion Deep Wrinkle Night Cream | https://www.rocskincare.com/products/retinol-correxion-deep-wrinkle-night-cream-1 |
| 13 | RoC | Retinol Correxion Deep Wrinkle Rich Cream | https://www.rocskincare.com/products/deep-wrinkle-rich-cream |
| 14 | RoC | Retinol Correxion Deep Wrinkle Filler | https://www.rocskincare.com/products/retinol-correxion-deep-wrinkle-filler |
| 15 | RoC | Retinol Correxion Deep Wrinkle Daily Moisturizer SPF 30 | https://www.rocskincare.com/products/retinol-correxion-deep-wrinkle-daily-moisturizer-spf-30 |
| 16 | RoC | Retinol Correxion Line Smoothing Night Serum Capsules | https://www.rocskincare.com/products/retinol-correxion-line-smoothing-night-serum-capsules |
| 17 | RoC | Retinol Correxion Line Smoothing Max Hydration Cream | https://www.rocskincare.com/products/retinol-correxion-max-daily-hydration-cream |
| 18 | RoC | Retinol Correxion Line Smoothing Triple Serum | https://www.rocskincare.com/products/retinol-correxion-line-smoothing-triple-serum |
| 19 | RoC | Derm Correxion Firming Serum Stick | https://www.rocskincare.com/products/derm-correxion-firming-serum-stick |
| 20 | RoC | Derm Correxion Fill + Treat Serum | https://www.rocskincare.com/products/derm-correxion-fill-treat-serum |
| 21 | RoC | Derm Correxion Contour Cream | https://www.rocskincare.com/products/derm-correxion-contour-cream |
| 22 | The Ordinary | Retinol 0.2% in Squalane | https://theordinary.com/en-us/retinol-02-in-squalane-serum-100439.html |
| 23 | The Ordinary | Retinol 0.3% Emulsion | https://theordinary.com/en-us/retinol-03-emulsion-100751.html |
| 24 | The Ordinary | Retinol 0.5% in Squalane | https://theordinary.com/en-us/retinol-05-in-squalane-serum-100440.html |
| 25 | The Ordinary | Retinol 1% in Squalane | https://theordinary.com/en-us/retinol-1-in-squalane-serum-100441.html |

### Brand "about" pages (2026-11-26)

| Brand | Pages |
|---|---|
| CeraVe | https://www.cerave.com/about-cerave |
| La Roche-Posay | https://www.laroche-posay.us/our-story.html |
| Olay | https://www.olay.com/pages/why-olay ; https://www.olay.com/pages/commitments |
| RoC | https://www.rocskincare.com/pages/about-us-roc-story |
| The Ordinary | https://theordinary.com/en-us/about-us.html |

### Retailers (US storefronts only)

- Brand website (official US site)
- Amazon US
- Sephora US
- Ulta Beauty US
- Walgreens US
- Target US
- Walmart US
- CVS US
- Kroger US
- TikTok Shop US

On Amazon US and Walmart US, only listings sold by the retailer itself or the brand's official storefront count.

## Appendix B – Build specification

### Task
Compile product-level and brand-level information for the retinol products in scope.

### Scope
- Market: United States only. Use official US brand websites and US retailer storefronts. Flag any non-US source explicitly.
- Products: only the 25 products in Appendix A. Do not add, drop or substitute products.
- Retailers: only the retailers in Appendix A.
- If a product is renamed, reformulated or discontinued, flag it in "Sources".

### Inputs
- Products and brands: Appendix A
- Prices: the user-supplied Prices file ("Availability" and "Price per ml – regular" sheets), processed with `scripts/price_stats.py`.

### Output
An .xlsx file named `Product_Brand_Profiles.xlsx` with three sheets, in this order: "Products", "Brands", "Sources".

### General formatting
- If a cell contains more than one item (e.g., several actives, claims, clinical results or retinol values), format it as a list: one item per line, each line starting with "- ". Use line breaks within the cell. Do not separate items with semicolons.
- Format all price cells as USD currency ($0.00). Write price ranges as "$min–$max" (e.g., "$19.49–$25.99"). If min equals max, write a single price.
- Round all prices to two decimals.
- Use a professional font (e.g., Arial 10), wrapped text, top alignment, bold shaded row labels and headers, and freeze panes at the first data cell.

### Scope of analysis
- Include every product in all fields and calculations, regardless of format (e.g., lotion, stick, capsule).
- If a product has more than one size in the Prices file, use only the row with the largest size. Ignore all other sizes for every field and calculation.

### Sheet 1: "Products"
- Transposed layout: one column per product, one row per attribute.
- Row 1 is the "Name" row: cell A1 contains "Name" and the product names are the column headers. Do not add any header, brand or grouping row above it.
- Column A holds the row labels. Group product columns by brand, in this order: CeraVe, La Roche-Posay, Olay, RoC, The Ordinary.
- Product names exactly as in Appendix A.
- Rows, in this order:
  - Name
  - Brand
  - Size [ml]: copy the value from the "Size [ml]" column of the Prices file (largest size only).
  - Format: e.g., cream, serum, emulsion, oil, capsule, lotion, stick
  - Retinol %: as stated by the brand. If the brand does not disclose it, search non-official sources (see Source rules). If a non-official source states a concentration, enter "not disclosed by brand" followed by each value with its source link in parentheses, as a list. If no source is found, enter "not disclosed".
  - Retinol delivery: the delivery or stabilisation system for retinol (e.g., encapsulation, time-release, anhydrous base, airtight single-dose packaging). Search beyond the product page: brand FAQs, ingredient or technology pages, press releases, patents, trade media and brand replies on retailer Q&A sections. If no product-specific information exists, enter the brand-level retinol technology (e.g., the brand's proprietary retinol name) and add "(brand-level; not product-specific)". If nothing is found at either level, enter "not disclosed".
  - Other actives: other active ingredients highlighted by the brand, verified against the INCI list
  - Effect claims: expected effects on the skin (e.g., reduces the look of wrinkles, firms, hydrates, evens tone), including target skin types and concerns. Do not include clinical results, percentages, sample sizes or study durations.
  - Formulation claims: formulation and certification claims (e.g., fragrance-free, paraben-free, non-comedogenic, vegan, cruelty-free/PETA-approved, dermatologist-tested, allergy-tested). Flag where the INCI list contradicts a claim (e.g., fragrance listed despite a sensitive-skin claim), starting the item with "FLAG:".
  - Clinical data: clinical results reported for the product. For each result, include the test basis where stated (n, duration, type of assessment: instrumental, expert-graded or self-assessment). If n or duration is not stated, write "n not stated" or "duration not stated". If no clinical data is reported, enter "none reported".
  - Price range [USD]: lowest to highest regular price across all retailers that list the product, from the product's row in the "Availability" sheet
  - Avg price [USD]: mean of the regular prices at all retailers that list the product, from the product's row in the "Availability" sheet
  - Price per ml range [USD]: lowest to highest value across all retailers that list the product, from the product's row in the "Price per ml – regular" sheet
  - Avg price per ml [USD]: mean of the values at all retailers that list the product, from the product's row in the "Price per ml – regular" sheet
  - Launch date: US launch date (YYYY-MM-DD, YYYY-MM or YYYY, depending on available precision). If not found, enter "not found".

### Sheet 2: "Brands"
- One column per brand: CeraVe, La Roche-Posay, Olay, RoC, The Ordinary. A1 contains "Attribute"; row 1 holds the brand names.
- Rows, in this order:
  - Parent company: company name only (no labels or qualifiers)
  - Brand values: the main claims and objectives in the brand's mission or "about us" statement on its official US website, summarised as a list
  - Slogan: the current official brand tagline. Search the official US brand website (including the homepage, "about" pages and retinol product detail pages) and the brand's official social media accounts (bios, pinned posts, recurring hashtags). If none exists, enter "not found".
  - Target audience: target consumer (e.g., age, gender, skin type, skin concern, retinol experience level), as communicated by the brand
  - Positioning: brand positioning as communicated by the brand (do not repeat the target audience)
  - Retinol ranges: names of all product ranges or lines offered by the brand in the US that include face products containing retinol, not limited to the product list. Always include the ranges of all listed products. Exclude:
    - products containing only other retinoids (e.g., retinal/retinaldehyde, Granactive Retinoid/HPR, retinyl esters without retinol)
    - eye creams, cleansers, peels/pads, masks, lip and body products
  - Products analysed: number of the brand's products (Excel COUNTIF formula referencing the "Brand" row in Sheet 1)
  - Flagship product: the brand's listed product with the highest number of reviews on the official US brand website. Record the review counts of all the brand's products and the collection date in Sheet 3. If the brand website does not show review counts, enter "not determined".
  - Formats: all formats in Sheet 1 for this brand
  - Retinol % range: lowest to highest concentration in Sheet 1 for this brand. Report brand-disclosed and non-official values separately, e.g., "brand: 0.2%–1%; non-official: 0.3% (1 product)". Note how many products have no concentration from any source.
  - Retinol delivery: all delivery systems in Sheet 1 for this brand
  - Other actives: all other active ingredients in Sheet 1 for this brand, without duplicates
  - Effect claims: synthesis of the recurring effect claims in Sheet 1 for this brand. Do not include clinical results, percentages, sample sizes or study durations.
  - Formulation claims: synthesis of the recurring formulation claims in Sheet 1 for this brand
  - Clinical data: summary of the clinical data in Sheet 1 for this brand. Name the product for each result. If no product reports clinical data, enter "none reported".
  - Price range [USD]: lowest to highest regular price across all of the brand's products and retailers (largest size only)
  - Avg price [USD]: mean of all individual regular prices for the brand's products (largest size only)
  - Price per ml range [USD]: lowest to highest price per ml across the brand's products, based on the "Price per ml range [USD]" row in Sheet 1
  - Avg price per ml [USD]: mean of all individual regular price-per-ml values for the brand's products (largest size only)

### Sheet 3: "Sources"
- One row per data point or group of data points from a single source.
- Columns: Sheet, Product or brand, Field, Source, URL, Collection date, Notes.
- Notes: discrepancies between sources, estimates, and reasons a value could not be found. For non-official retinol concentrations, state the source type (e.g., brand customer-service reply, influencer, dermatologist, retailer, ingredient database) and the publication date. For the flagship product, list the review counts per product.

### Calculations
- Prices: use regular prices only, from the retailers in Appendix A. Exclude promotional prices, member and subscription prices, and "not listed" and "not verified" cells. `scripts/price_stats.py` applies these rules.
- Use Excel formulas that reference source cells where technically feasible. The Prices file is a separate workbook, so enter price values and note the calculation method in Sheet 3.

### Source rules
- Use the brand's official US website as the primary source for all product and brand information.
- If information is not on the official website, use, in order:
  1. Official press releases or company reports (brand or parent company)
  2. Established trade or business media
  3. Product packaging or INCI lists on the listed retailers' US websites
- Exception for retinol concentration only: if no source above discloses it, also search non-official sources, including:
  - brand replies on retailer Q&A sections and brand customer-service statements
  - the brand's official social media accounts and replies (Instagram, TikTok, YouTube, Facebook, X, Reddit)
  - dermatologists, cosmetic chemists and influencers on social media
  - beauty media, non-US brand websites and ingredient databases (e.g., INCIDecoder, Skinsort)
  Prefer statements attributed to the brand over third-party ones. Do not infer concentrations from INCI position.
- Do not use third-party estimates of launch date as facts. If used, label them as estimates in the cell and in Sheet 3.
- Summarise claims and clinical data in concise wording. Do not reproduce long marketing text verbatim.

### After completion
Summarise in bullet points:
- Fields that could not be filled, by product or brand
- Retinol concentrations found only in non-official sources, by product, with source type
- Retinol delivery entries that use brand-level information only
- Discrepancies between official websites and other sources
- Conflicts, uncertainty and assumptions

## Appendix C – Comparison rules

The comparison covers the "Products" and "Brands" sheets only. `scripts/compare_profiles.py diff` already removes differences in formatting, whitespace, case, list markers, item order and punctuation. Every remaining candidate needs a decision.

### Keep (content change)
- Any change in a number: price, price range, price per ml, size, retinol %, n, study duration, result percentage, review-based flagship, product count.
- A value appears or disappears: e.g., "not disclosed" → "0.3%"; "none reported" → a clinical result; "not found" → a launch date.
- A list gains or loses an item with a different meaning: a new active ingredient, claim, skin type, concern, format, delivery system, range, certification or FLAG.
- A change of category or status: e.g., brand-level → product-specific delivery; "brand" → "non-official" retinol source; a different parent company, slogan, flagship product or format.
- A changed date (launch date) or a changed precision of a date (2026 → 2026-09).
- A product or brand added or removed, or a row label added or removed.

### Drop (wording only)
- Synonyms or rephrasing with the same meaning: "Reduces the look of wrinkles" vs "Visibly reduces wrinkles"; "fragrance free" vs "free of added fragrance".
- Splitting or merging list items without adding or removing meaning.
- Adding or dropping an INCI name in parentheses for an ingredient that was already listed.
- Changes in the level of detail of the same claim (e.g., "hydrates" vs "provides hydration").
- Spelling, capitalisation, British vs American English, punctuation, abbreviations.

If unsure, keep the change and say in the chat summary that it may be wording only.

### Display in the comparison file
- Single-value cells: `old → new` (e.g., `$25.19 → $24.50`, `not disclosed → 0.3%`).
- List cells: only the changed items, one per line:
  - `- (none) → added item`
  - `- removed item → (none)`
  - `- old item → new item` (when one item was replaced by another)
- Added product or brand column: header gets the suffix " [added]"; each filled cell is `(none) → new value`.
- Removed product or brand column: header gets the suffix " [removed]"; each filled cell is `old value → (none)`.

## Appendix D – Scripts

### scripts/price_stats.py

```python
#!/usr/bin/env python3
"""Compute the price fields for Product_Brand_Profiles.xlsx from a Prices file.

Usage: python price_stats.py Prices.xlsx [--out price_stats.json]

Reads the "Availability" and "Price per ml – regular" sheets. For each product,
keeps only the row with the largest size. Numeric cells are prices; any text
("not listed", "not verified", etc.) is excluded. If the price-per-ml sheet has
no cached values (file saved without recalculation), price per ml is computed as
price / ROUND(size, 0), matching the Prices file's own formula, and a warning is
printed.
"""
import argparse, json, statistics, sys
import openpyxl

PRODUCTS = [
    ("CeraVe", "Resurfacing Retinol Serum"),
    ("CeraVe", "Skin Renewing Retinol Serum"),
    ("CeraVe", "Skin Renewing Day Cream"),
    ("La Roche-Posay", "Retinol B3 Pure Retinol Serum"),
    ("La Roche-Posay", "Redermic R Retinol Cream"),
    ("Olay", "Regenerist Retinol24 Night Moisturizer"),
    ("Olay", "Regenerist Retinol24 MAX Night Moisturizer"),
    ("Olay", "Regenerist Retinol Starter Lotion"),
    ("Olay", "Retinol24 Night Smoothing Serum"),
    ("Olay", "Retinol24 MAX Night Smoothing Serum"),
    ("RoC", "Retinol Correxion Deep Wrinkle Serum"),
    ("RoC", "Retinol Correxion Deep Wrinkle Night Cream"),
    ("RoC", "Retinol Correxion Deep Wrinkle Rich Cream"),
    ("RoC", "Retinol Correxion Deep Wrinkle Filler"),
    ("RoC", "Retinol Correxion Deep Wrinkle Daily Moisturizer SPF 30"),
    ("RoC", "Retinol Correxion Line Smoothing Night Serum Capsules"),
    ("RoC", "Retinol Correxion Line Smoothing Max Hydration Cream"),
    ("RoC", "Retinol Correxion Line Smoothing Triple Serum"),
    ("RoC", "Derm Correxion Firming Serum Stick"),
    ("RoC", "Derm Correxion Fill + Treat Serum"),
    ("RoC", "Derm Correxion Contour Cream"),
    ("The Ordinary", "Retinol 0.2% in Squalane"),
    ("The Ordinary", "Retinol 0.3% Emulsion"),
    ("The Ordinary", "Retinol 0.5% in Squalane"),
    ("The Ordinary", "Retinol 1% in Squalane"),
]
BRANDS = ["CeraVe", "La Roche-Posay", "Olay", "RoC", "The Ordinary"]
RETAILERS = ["Brand website", "Amazon US", "Sephora US", "Ulta Beauty US", "Walgreens US",
             "Target US", "Walmart US", "CVS US", "Kroger US", "TikTok Shop US"]
PPML_SHEET_CANDIDATES = ["Price per ml – regular", "Price per ml - regular", "Price per ml — regular"]


def norm(s):
    return " ".join(str(s).replace("’", "'").split()).lower() if s is not None else ""


def money(x):
    return f"${x:,.2f}"


def rng(lo, hi):
    lo, hi = round(lo, 2), round(hi, 2)
    return money(lo) if lo == hi else f"{money(lo)}–{money(hi)}"


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def read_sheet(ws):
    rows = list(ws.iter_rows(values_only=True))
    header = [norm(h) for h in rows[0]]
    def col(name):
        n = norm(name)
        return header.index(n) if n in header else None
    idx = {k: col(k) for k in ["Name", "Brand", "Size [ml]"]}
    ret_idx = {r: col(r) for r in RETAILERS}
    out = []
    for r in rows[1:]:
        if idx["Name"] is None or r[idx["Name"]] in (None, ""):
            continue
        out.append({"name": r[idx["Name"]], "brand": r[idx["Brand"]] if idx["Brand"] is not None else None,
                    "size": r[idx["Size [ml]"]] if idx["Size [ml]"] is not None else None,
                    "cells": {k: (r[i] if i is not None else None) for k, i in ret_idx.items()}})
    missing_cols = [k for k, i in ret_idx.items() if i is None]
    return out, missing_cols


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prices")
    ap.add_argument("--out", default="price_stats.json")
    a = ap.parse_args()
    warnings = []
    wb = openpyxl.load_workbook(a.prices, data_only=True)
    if "Availability" not in wb.sheetnames:
        sys.exit("ERROR: sheet 'Availability' not found. Sheets: %s" % wb.sheetnames)
    ppml_name = next((s for s in PPML_SHEET_CANDIDATES if s in wb.sheetnames), None)
    avail, miss = read_sheet(wb["Availability"])
    if miss:
        warnings.append(f"Availability: retailer columns not found: {miss}")
    ppml = []
    if ppml_name:
        ppml, miss2 = read_sheet(wb[ppml_name])
        if miss2:
            warnings.append(f"{ppml_name}: retailer columns not found: {miss2}")
    else:
        warnings.append("Sheet 'Price per ml – regular' not found; price per ml computed as price / ROUND(size, 0).")

    products, brand_acc = {}, {b: {"p": [], "ml": [], "ml_min": [], "ml_max": []} for b in BRANDS}
    for brand, name in PRODUCTS:
        rows = [r for r in avail if norm(r["name"]) == norm(name)]
        if not rows:
            warnings.append(f"Product not found in Availability: {name}")
            products[name] = None
            continue
        rows = [r for r in rows if is_num(r["size"])] or rows
        best = max(rows, key=lambda r: r["size"] if is_num(r["size"]) else -1)
        others = [r["size"] for r in rows if r is not best]
        if others:
            warnings.append(f"{name}: multiple sizes {[best['size']] + others}; using largest ({best['size']}).")
        prices = {k: v for k, v in best["cells"].items() if is_num(v)}
        excluded = {k: v for k, v in best["cells"].items() if not is_num(v)}
        # price per ml: matching row (same name and size) in ppml sheet
        mlrow = next((r for r in ppml if norm(r["name"]) == norm(name) and r["size"] == best["size"]), None)
        ml = {}
        for k, p in prices.items():
            v = mlrow["cells"].get(k) if mlrow else None
            if is_num(v):
                ml[k] = v
            else:
                if is_num(best["size"]) and round(best["size"]) > 0:
                    ml[k] = p / round(best["size"])
                if mlrow is not None:
                    warnings.append(f"{name} / {k}: no cached price-per-ml value; computed price / ROUND(size, 0). Recalculate the Prices file if this is unexpected.")
        if not prices:
            warnings.append(f"{name}: no numeric regular prices.")
            products[name] = {"brand": brand, "size": best["size"], "prices": {}, "excluded": excluded}
            continue
        pv, mv = list(prices.values()), list(ml.values())
        products[name] = {
            "brand": brand, "size": best["size"], "prices": prices, "price_per_ml": ml, "excluded": excluded,
            "Price range [USD]": rng(min(pv), max(pv)), "Avg price [USD]": round(statistics.mean(pv), 2),
            "Price per ml range [USD]": rng(min(mv), max(mv)) if mv else None,
            "Avg price per ml [USD]": round(statistics.mean(mv), 2) if mv else None,
        }
        acc = brand_acc[brand]
        acc["p"] += pv; acc["ml"] += mv
        if mv:
            acc["ml_min"].append(min(mv)); acc["ml_max"].append(max(mv))
    brands = {}
    for b, acc in brand_acc.items():
        if not acc["p"]:
            brands[b] = None; continue
        brands[b] = {
            "Price range [USD]": rng(min(acc["p"]), max(acc["p"])),
            "Avg price [USD]": round(statistics.mean(acc["p"]), 2),
            "Price per ml range [USD]": rng(min(acc["ml_min"]), max(acc["ml_max"])) if acc["ml_min"] else None,
            "Avg price per ml [USD]": round(statistics.mean(acc["ml"]), 2) if acc["ml"] else None,
            "n_prices": len(acc["p"]),
        }
    extra = sorted({r["name"] for r in avail if norm(r["name"]) not in {norm(n) for _, n in PRODUCTS}})
    if extra:
        warnings.append(f"Products in Prices file not in scope (ignored): {extra}")
    json.dump({"products": products, "brands": brands, "warnings": warnings}, open(a.out, "w"), indent=1, ensure_ascii=False)
    for w in warnings:
        print("WARNING:", w)
    print(f"Wrote {a.out}: {sum(1 for v in products.values() if v)} of {len(PRODUCTS)} products.")


if __name__ == "__main__":
    main()
```

### scripts/compare_profiles.py

```python
#!/usr/bin/env python3
"""Compare two versions of Product_Brand_Profiles.xlsx ("Products" and "Brands" sheets only).

Step 1 – candidates:
    python compare_profiles.py diff previous.xlsx new.xlsx --out candidates.json
Step 2 – review candidates.json (set "keep" and optional "display"), save as reviewed.json
Step 3 – comparison file:
    python compare_profiles.py build new.xlsx reviewed.json --out Product_Brand_Profiles_Comparison.xlsx

Cells are matched by row label (column A) and column header (product or brand
name), not by position. Formatting, whitespace, case, list markers, item order,
dash/quote styles and trailing punctuation are ignored. Numbers are compared
after rounding to 2 decimals. Formula cells are compared by cached value, so
recalculate the new file first.
"""
import argparse, json, re, sys
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

SHEETS = ["Products", "Brands"]
ARROW = " → "


def header_row(ws, sheet):
    """Products: the row whose column A is 'Name' (handles older layouts with an extra top row).
    Brands: row 1."""
    if sheet == "Products":
        for r in range(1, 6):
            v = ws.cell(r, 1).value
            if isinstance(v, str) and v.strip().lower() == "name":
                return r
    return 1


def read(path):
    wb_v = openpyxl.load_workbook(path, data_only=True)
    wb_f = openpyxl.load_workbook(path)
    out, warnings = {}, []
    for s in SHEETS:
        if s not in wb_v.sheetnames:
            warnings.append(f"{path}: sheet '{s}' missing")
            continue
        ws, wf = wb_v[s], wb_f[s]
        h = header_row(ws, s)
        cols = []
        for c in range(2, ws.max_column + 1):
            v = ws.cell(h, c).value
            if v not in (None, ""):
                cols.append((c, str(v).strip()))
        rows = []
        if s == "Products":
            rows.append((h, "Name"))
        for r in range(h + 1, ws.max_row + 1):
            v = ws.cell(r, 1).value
            if v not in (None, ""):
                rows.append((r, str(v).strip()))
        cells = {}
        for r, rl in rows:
            for c, cl in cols:
                v = ws.cell(r, c).value
                f = wf.cell(r, c).value
                if v is None and isinstance(f, str) and f.startswith("="):
                    warnings.append(f"{path}: {s}!{get_column_letter(c)}{r} formula has no cached value; recalculate the file")
                    v = f
                cells[(rl, cl)] = v
        out[s] = {"rows": [rl for _, rl in rows], "cols": [cl for _, cl in cols], "cells": cells}
    return out, warnings


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def items(v):
    if v is None:
        return []
    s = str(v).replace("\r", "")
    parts = [p for p in s.split("\n") if p.strip()]
    return [re.sub(r"^\s*[-•*]\s*", "", p).strip() for p in parts]


def norm_item(t):
    t = t.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    t = t.replace("–", "-").replace("—", "-").replace("−", "-")
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"[\s.;,:]+$", "", t)
    return t


def norm_value(v):
    if v is None:
        return ("empty",)
    if is_num(v):
        return ("num", round(float(v), 2))
    s = str(v).strip()
    m = re.fullmatch(r"\$?\s*(-?[\d,]*\.?\d+)", s)
    if m:
        try:
            return ("num", round(float(m.group(1).replace(",", "")), 2))
        except ValueError:
            pass
    return ("text", tuple(sorted(norm_item(i) for i in items(s))))


def disp(v, label):
    if v is None or v == "":
        return "(none)"
    if is_num(v):
        if "[USD]" in label:
            return f"${v:,.2f}"
        return f"{v:g}" if isinstance(v, float) else str(v)
    return str(v)


def diff(prev_path, new_path, out):
    prev, w1 = read(prev_path)
    new, w2 = read(new_path)
    cands, structure = [], []
    n = 0
    for s in SHEETS:
        if s not in prev or s not in new:
            continue
        P, N = prev[s], new[s]
        add_cols = [c for c in N["cols"] if c not in P["cols"]]
        rem_cols = [c for c in P["cols"] if c not in N["cols"]]
        add_rows = [r for r in N["rows"] if r not in P["rows"]]
        rem_rows = [r for r in P["rows"] if r not in N["rows"]]
        for c in add_cols: structure.append({"sheet": s, "type": "added_column", "label": c})
        for c in rem_cols: structure.append({"sheet": s, "type": "removed_column", "label": c})
        for r in add_rows: structure.append({"sheet": s, "type": "added_row", "label": r})
        for r in rem_rows: structure.append({"sheet": s, "type": "removed_row", "label": r})
        all_rows = N["rows"] + [r for r in rem_rows]
        all_cols = N["cols"] + [c for c in rem_cols]
        for r in all_rows:
            for c in all_cols:
                ov = P["cells"].get((r, c))
                nv = N["cells"].get((r, c))
                if norm_value(ov) == norm_value(nv):
                    continue
                if c in add_cols or r in add_rows:
                    kind = "added"
                elif c in rem_cols or r in rem_rows:
                    kind = "removed"
                else:
                    kind = "changed"
                oi, ni = items(ov) if not is_num(ov) else [], items(nv) if not is_num(nv) else []
                on, nn = {norm_item(i): i for i in oi}, {norm_item(i): i for i in ni}
                n += 1
                cands.append({
                    "id": n, "sheet": s, "row": r, "column": c, "kind": kind,
                    "old": disp(ov, r), "new": disp(nv, r),
                    "items_removed": [on[k] for k in on if k not in nn],
                    "items_added": [nn[k] for k in nn if k not in on],
                    "keep": None, "display": None,
                })
    res = {"previous": prev_path, "new": new_path, "warnings": w1 + w2,
           "structure_changes": structure, "candidates": cands}
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)
    for w in w1 + w2:
        print("WARNING:", w)
    print(f"{len(cands)} candidate differences; {len(structure)} structural changes. Wrote {out}")


def build(new_path, reviewed_path, out):
    new, _ = read(new_path)
    rv = json.load(open(reviewed_path))
    undecided = [c["id"] for c in rv["candidates"] if c.get("keep") is None]
    if undecided:
        sys.exit(f"ERROR: candidates without a keep decision: {undecided}")
    kept = [c for c in rv["candidates"] if c.get("keep")]
    F = Font(name="Arial", size=10); FB = Font(name="Arial", size=10, bold=True)
    HDR = PatternFill("solid", fgColor="D9E1F2"); CHG = PatternFill("solid", fgColor="FFF2CC")
    WR = Alignment(wrap_text=True, vertical="top")
    th = Side(style="thin", color="BFBFBF"); BOR = Border(left=th, right=th, top=th, bottom=th)
    wb = openpyxl.Workbook(); wb.remove(wb.active)
    struct = rv.get("structure_changes", [])
    for s in SHEETS:
        if s not in new:
            continue
        ws = wb.create_sheet(s)
        rem_cols = [x["label"] for x in struct if x["sheet"] == s and x["type"] == "removed_column"]
        add_cols = [x["label"] for x in struct if x["sheet"] == s and x["type"] == "added_column"]
        rem_rows = [x["label"] for x in struct if x["sheet"] == s and x["type"] == "removed_row"]
        add_rows = [x["label"] for x in struct if x["sheet"] == s and x["type"] == "added_row"]
        cols = new[s]["cols"] + rem_cols
        rows = list(new[s]["rows"]) + rem_rows
        if s == "Products":
            rows = [r for r in rows if r != "Name"]
            ws.cell(1, 1, "Name")
        else:
            ws.cell(1, 1, "Attribute")
        def head(c):
            return c + (" [added]" if c in add_cols else " [removed]" if c in rem_cols else "")
        def lab(r):
            return r + (" [added]" if r in add_rows else " [removed]" if r in rem_rows else "")
        for j, c in enumerate(cols, start=2):
            ws.cell(1, j, head(c))
        for i, r in enumerate(rows, start=2):
            ws.cell(i, 1, lab(r))
        rpos = {r: i for i, r in enumerate(rows, start=2)}
        cpos = {c: j for j, c in enumerate(cols, start=2)}
        for k in kept:
            if k["sheet"] != s:
                continue
            if k["row"] == "Name":
                continue  # header changes are shown via [added]/[removed]
            val = k.get("display") or f"{k['old']}{ARROW}{k['new']}"
            cell = ws.cell(rpos[k["row"]], cpos[k["column"]], val)
            cell.fill = CHG
        for row in ws.iter_rows(min_row=1, max_row=len(rows) + 1, max_col=len(cols) + 1):
            for c in row:
                c.font = F; c.alignment = WR; c.border = BOR
        for j in range(1, len(cols) + 2):
            ws.cell(1, j).font = FB; ws.cell(1, j).fill = HDR
        for i in range(1, len(rows) + 2):
            ws.cell(i, 1).font = FB; ws.cell(i, 1).fill = HDR
        ws.column_dimensions["A"].width = 24
        for j in range(2, len(cols) + 2):
            ws.column_dimensions[get_column_letter(j)].width = 40
        ws.freeze_panes = "B2"
    wb.save(out)
    print(f"Wrote {out}: {len(kept)} content changes shown.")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("diff"); d.add_argument("previous"); d.add_argument("new"); d.add_argument("--out", default="candidates.json")
    b = sp.add_parser("build"); b.add_argument("new"); b.add_argument("reviewed"); b.add_argument("--out", default="Product_Brand_Profiles_Comparison.xlsx")
    a = ap.parse_args()
    if a.cmd == "diff":
        diff(a.previous, a.new, a.out)
    else:
        build(a.new, a.reviewed, a.out)


if __name__ == "__main__":
    main()
```