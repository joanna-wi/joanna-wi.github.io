---
name: "prices"
description: Collect current US retailer prices, availability and promotions for 25 retinol products (CeraVe, La Roche-Posay, Olay, RoC, The Ordinary) into a dated Prices workbook, then compare it with the previous version on GitHub and return a differences workbook.
---

# Retinol retailer prices

Collect which retailers sell which products, the current regular and promotional prices, and price per ml. Build `Prices_<YYYY-MM-DD>.xlsx`. Compare it with the previous version on GitHub. Return two files and a short list of differences.

Everything needed is in this file: the product list, the retailer list, the rules, and the scripts. Do not ask the user for context files.

## Requirements

- **A browser tool** (the built-in browser or Claude in Chrome). Retailer pages need a real browser; plain web fetch cannot render them. If no browser tool is available, say so and stop.
- **A shell with Python 3 and openpyxl** (preinstalled in Claude's workspace). LibreOffice is optional; it only fills cached formula values.
- **Network access to GitHub** to fetch the previous file. Fallback: ask the user to upload it.
- **The user is present.** The workflow pauses for the user. Do not run it unattended.

## Fixed inputs

### Products (25 products; rows are per pack size)

| Brand | Product | Parent company (context only) | Sizes last seen [ml] | Known UPC/GTIN (verify) |
|---|---|---|---|---|
| CeraVe | Resurfacing Retinol Serum | L’Oréal | 29.6 | 3606000512276 |
| CeraVe | Skin Renewing Retinol Serum | L’Oréal | 29.6 | 0301872483015 (brand); 3606000537316 (Ulta, Kroger) |
| CeraVe | Skin Renewing Day Cream | L’Oréal | 52.0 (1.76 oz) |  |
| La Roche-Posay | Retinol B3 Pure Retinol Serum | L’Oréal | 29.6 | 3337875694469 |
| La Roche-Posay | Redermic R Retinol Cream | L’Oréal | 29.6 | 3337872413063 |
| Olay | Regenerist Retinol24 Night Moisturizer | Procter & Gamble | 14.8; 50.3 | 075609198199 (0.5 oz); 075609198168 (1.7 oz) |
| Olay | Regenerist Retinol24 MAX Night Moisturizer | Procter & Gamble | 50.3 | 075609199202 |
| Olay | Regenerist Retinol Starter Lotion | Procter & Gamble | 50.3 | 075609216077 |
| Olay | Retinol24 Night Smoothing Serum | Procter & Gamble | 38.4 | 075609198175 |
| Olay | Retinol24 MAX Night Smoothing Serum | Procter & Gamble | 38.4 | 075609199400 |
| RoC | Retinol Correxion Deep Wrinkle Serum | RoC Skincare (independent) | 30 | 840103284446 |
| RoC | Retinol Correxion Deep Wrinkle Night Cream | RoC Skincare (independent) | 30 | 840103283210 |
| RoC | Retinol Correxion Deep Wrinkle Rich Cream | RoC Skincare (independent) | 50 | 840103215419 |
| RoC | Retinol Correxion Deep Wrinkle Filler | RoC Skincare (independent) | 30 | 840103283227 |
| RoC | Retinol Correxion Deep Wrinkle Daily Moisturizer SPF 30 | RoC Skincare (independent) | 30 | 840103284880 |
| RoC | Retinol Correxion Line Smoothing Night Serum Capsules | RoC Skincare (independent) | 10.3 (30 ct); 3.4 (10 ct mini, estimate) | 840103210155 (30 ct); 840103210025 (mini) |
| RoC | Retinol Correxion Line Smoothing Max Hydration Cream | RoC Skincare (independent) | 50.3 | 840103280028 (not the Fragrance Free variant 840103280097) |
| RoC | Retinol Correxion Line Smoothing Triple Serum | RoC Skincare (independent) | 30 | 840103216195 |
| RoC | Derm Correxion Firming Serum Stick | RoC Skincare (independent) | 30 | 840103213026 |
| RoC | Derm Correxion Fill + Treat Serum | RoC Skincare (independent) | 10; 15 | 840103210506 (10 ml); 840103212074 (15 ml) |
| RoC | Derm Correxion Contour Cream | RoC Skincare (independent) | 50.3 | 840103211343 |
| The Ordinary | Retinol 0.2% in Squalane | The Estée Lauder Companies | 30 |  |
| The Ordinary | Retinol 0.3% Emulsion | The Estée Lauder Companies | 30 |  |
| The Ordinary | Retinol 0.5% in Squalane | The Estée Lauder Companies | 30 | 769915194012 |
| The Ordinary | Retinol 1% in Squalane | The Estée Lauder Companies | 30 |  |

Sizes and UPCs are hints from the last run (2026-11-24). Re-check them. Add a row for any new pack size found. Do not add, drop or substitute products.

### Retailers (column order in the workbook)

1. Brand website
2. Amazon US
3. Sephora US
4. Ulta Beauty US
5. Walgreens US
6. Target US
7. Walmart US
8. CVS US
9. Kroger US
10. TikTok Shop US

All US storefronts. "Brand website" = the brand's official US website.

## Workflow

Create a task list with these steps. Tell the user in one sentence what you are about to do, then start.

1. **Set up.** Write the three scripts below to `scripts/` in the working directory, verbatim. Create `data.json` (schema below) with today's date.
2. **Collect** (rules and site tips below). Brand websites first (they fix names, sizes and UPCs), then each retailer. Write every data point into `data.json` as you go, with its URL.
3. **Access problems → pause.** When a site blocks access (human-verification check, CAPTCHA, login wall, country restriction, "Access denied", blank page, "page unavailable"):
   - Stop work on that retailer. Tell the user which site, what you see, and what they could do (e.g., solve the check in the browser pane, sign in, wait and retry). Continue with other retailers while waiting.
   - If the block cannot be fixed by the user in the browser (e.g., Amazon's "Access restricted" notice for AI agents, a country restriction), ask the user to collect that retailer's data manually. Generate a template with `python scripts/manual_data.py make data.json "<Platform A>,<Platform B>" Manual_prices_<date>.xlsx` and send it. In the chat, list the platforms and the products (Brand – Name – size) they need to cover.
   - **Wait until the user confirms they will do it** before continuing. Then finish all other retailers.
   - When the filled template comes back, run `python scripts/manual_data.py merge data.json <file>`. If the user declines, record "not verified" for that retailer and explain in a Notes row.
4. **Build.** `python scripts/build_prices.py data.json Prices_<date>.xlsx`. Fix any `DATA ERROR` in `data.json` and rerun. If LibreOffice is available (e.g., the xlsx skill's `recalc.py`), recalculate the file and confirm zero formula errors.
5. **Fetch the previous version.** Shell: `curl -sSL -o Prices_previous.xlsx https://raw.githubusercontent.com/joanna-wi/joanna-wi.github.io/Project-3/Distribution/Prices.xlsx`. Check that it opens with openpyxl and has the sheet "Availability". If the download fails, ask the user to upload the previous file.
6. **Compare.** `python scripts/compare_prices.py Prices_previous.xlsx Prices_<date>.xlsx Prices_comparison_<date>.xlsx`. It prints a JSON summary.
7. **Check.** Open both files. Spot-check 3 prices against their source URLs and 3 per-ml values by hand. Confirm every product appears and no retailer cell is empty.
8. **Deliver.** Send `Prices_<date>.xlsx` and `Prices_comparison_<date>.xlsx`. In the chat, write a concise list of differences (format below).

## Output: Prices_<date>.xlsx (built by the script)

Sheets in order: "Availability", "Price per ml – regular", "Promotions", "Price per ml – promotional", "Notes".

- **Availability:** Name, Brand, Size [ml], then one column per retailer. One row per product size. Retailer cell = regular (non-promotional) price in USD, or "not listed", or "not verified". Brand website column: "not listed" for other brands' products.
- **Price per ml – regular:** same grid. Formula: regular price ÷ size rounded to whole ml (`ROUND($C,0)`). Text cells copied.
- **Promotions:** one row per listing with an active promotion. Name, Brand, Size [ml], Retailer, Price [USD] (formula link to Availability), Promotional price [USD] (number, or formula `=ROUND(E*(1-pct),2)` for percentage offers), URL, Notes (conditions only: type and size, code, end date, minimum purchase, member/subscription, online/in-store, quantity limits, site-wide).
- **Price per ml – promotional:** promotional price (looked up by Name, Size [ml], Retailer with COUNTIFS/SUMIFS) ÷ size rounded to whole ml. Listed but no promotion: "no promotion". Text cells copied.
- **Notes:** Type, Name, Brand, Size [ml], Retailer, Note, URL, Collection date. Access problems, method, sizes, name variants, price issues, stock, promotions not recorded, availability. Then one "Source" row per price data point. Then the change log.
- **Formatting** (fixed in the script): Arial 10, all text black. Header row bold, fill #D9E1F2, wrapped. Size [ml] shown as whole numbers ("0"). Availability prices and Promotions prices in USD format with 2 decimals. Per-ml cells one decimal. Numbers in columns D–M of the three grid sheets bold green (#008000) via conditional formatting. Prices are plain numbers, never hyperlinks. Freeze panes D2 (grids), A2 (other sheets).

## Output: Prices_comparison_<date>.xlsx (built by the script)

Same five sheets and headers. Rows are matched by Name + Brand + Size (Promotions: + Retailer; Notes: all columns except Collection date). Only rows with differences appear. Key columns are always filled. A differing cell shows `old → new`; "—" means absent. Equal cells are blank. Formula cells are compared by value. Rows or columns present in only one file show as `— → new` or `old → —`.

## Chat summary format

Concise bullet list, grouped:
- Retailer coverage changes (retailers or products now listed / no longer listed).
- Regular price changes (product, retailer, old → new; largest first).
- Promotion changes (new, ended, changed).
- Rows or columns added or removed.
- Notes changes only if material.
Then brief bullets on: conflicting information; uncertainty level (high: single or low-tier source, estimate; medium: one credible source; low: cross-validated); assumptions made.

## Collection rules

**Scope**
- Brand website: check each brand's own products only. Other brands' products → "not listed".
- All other retailers: check every product.
- US storefronts only. Record the collection date (ISO format) for every data point.

**Availability values**
- Listed in that size → regular price (number, 2 decimals).
- Not sold in that size → "not listed", only after checking the retailer's own website (search by brand and by product name; UPC where possible).
- Site could not be checked → "not verified". Explain in Notes.
- Out of stock but listed → enter the price; add a "Stock" note. Exception: a product page that cannot be bought through any fulfilment option (e.g., Kroger "Unavailable" for all options) counts as "not listed".
- Price hidden ("See price in cart", "Prices may vary") → "not verified"; add a "Price" note. Do not add items to a cart.
- Brand website shows a price but links to other retailers for purchase → enter the displayed price.

**Sellers**
- Amazon US: only listings sold by Amazon or the brand's official storefront. Third-party only → "not listed"; note it.
- Walmart US: any seller, including third parties. Several sellers → use the featured offer on the product page. Note the seller if third-party.

**Matching and names**
- Match by exact name and size; confirm by UPC/GTIN where available.
- Retailer uses a different name → record the retailer's name in a "Name" note. Renamed, reformulated or discontinued → flag it.

**Sizes**
- Use the ml value stated on the product or listing. Only fl oz stated → × 29.57, round to 1 decimal. Only "oz" and unclear whether fluid or weight → convert as fl oz.
- One row per pack size. A listing stating 1 fl oz / 1 oz with a matching UPC or name goes into the product's existing ~30 ml row (likewise 1.7 oz ↔ 50 ml); note the stated size if it differs.
- Count-only packs (RoC capsules: 30-count = 10.3 ml; 10-count mini = 3.4 ml, an estimate) → keep these rows; label estimates in Notes.

**Prices**
- Regular price = the non-promotional price: the "was", "list", "regularly" or strike-through price when a reduced price is shown. Exclude member and subscription prices from the regular price.
- Promotional price = a lower price available now. Include: temporary price reductions, sale/rollback prices, site-wide promotions, publicly advertised promo codes, member prices (free sign-up), subscription prices, bundles/kits/value sets with a per-unit price, minimum-spend and minimum-quantity offers (e.g., Buy 1 Get 1 50% off → per-unit price when buying 2 = 25% off).
- One Promotions row per listing: use the lowest single-unit price. List the other concurrent offers in that row's Notes.
- Percentage or fixed-amount offers on one listing → enter as `{"pct": x}` (the script writes a formula) and state the discount in Notes.
- Do not record as promotions: gifts with purchase, rewards points, credit-card offers, manufacturer coupons of unstated value, codes valid on "select purchases" where eligible items cannot be identified. Mention them in a "Promo" note.

**Estimates and conflicts**
- Label every estimate in Notes and state the method.
- Record conflicting sizes, names or UPCs across retailers in Notes.

## Site tips (from previous runs; re-check, they change)

- **rocskincare.com, olay.com (Shopify):** open any product page, then read `/products/<handle>.js` with JavaScript in the page (price, compare-at, barcode, selling-plan prices for Subscribe & Save). Olay shows size only as a unit price ($/oz): size = price ÷ unit price. Olay member price: "Log in to save 25% or more"; codes are shown on the page.
- **cerave.com:** price on the product page; size in page data ("dimension35"). "Save up to $2" = manufacturer coupon (not a promotion).
- **laroche-posay.us:** may show a Cloudflare check (ask the user to solve it). Size not shown; use 1 fl oz (29.6 ml) as stated by retailers. Site-wide codes appear in a banner.
- **theordinary.com/en-us:** price and size on the product page; gifts with purchase only.
- **sephora.com:** read product and search pages normally. Do not call Sephora's internal APIs (refused previously). Brand pages for CeraVe, La Roche-Posay, Olay, RoC returned 404 last time.
- **ulta.com:** product page JSON-LD has GTIN and current offer price; the page shows "regularly $X" when on sale; "Replenish & Save" = 5% subscription discount.
- **walgreens.com:** product pages returned 403 and search results errored. Search-box suggestions panel showed price, sale price and offers (4 items per query). Ask the user before using this lower-confidence route.
- **target.com:** first search worked, later searches showed "This page is currently unavailable". Ask the user (e.g., to open target.com in the browser pane and search once, then retry).
- **walmart.com:** search pages and product pages carry `__NEXT_DATA__` JSON (product page: current and "was" price, seller, UPC). Ignore old-UPC duplicate listings.
- **kroger.com:** a product page that exists by UPC does NOT mean the product is listed. On 2026-11-24 every in-scope item reached by UPC showed "Unavailable" for Pickup, Kroger Delivery and All Delivery, and the user confirmed these were in fact not listed. Rule: record a Kroger price only if at least one fulfilment option (pickup, delivery or shipping) is available; if all show "Unavailable", or the UPC page returns HTTP 410, record "not listed" and add a "Availability" note. UPC page: `https://www.kroger.com/p/x/<13 digits>` = UPC without its check digit, left-padded with zeros (e.g., 840103284446 → 0084010328444). Keyword search shows only in-store items. Prices are store-specific; note the store.
- **amazon.com:** shows "Access restricted" to AI agents → manual collection.
- **TikTok Shop US:** blank or redirected outside the US → manual collection.
- **CVS US:** not tested yet.

## data.json schema

```json
{
 "collection_date": "YYYY-MM-DD",
 "rows": [
  {"brand": "RoC", "name": "Retinol Correxion Deep Wrinkle Serum", "size_ml": 30,
   "prices": {"Brand website": 21.99, "Amazon US": "not verified", "...": "one key per retailer"},
   "urls": {"Brand website": "https://..."},
   "manual": ["Amazon US"]}
 ],
 "promotions": [
  {"brand": "RoC", "name": "...", "size_ml": 30, "retailer": "Brand website",
   "promo": {"pct": 0.10}, "url": "https://...", "notes": "Subscribe & Save ..."},
  {"brand": "...", "name": "...", "size_ml": 29.6, "retailer": "Walmart US", "promo": 16.49, "url": "...", "notes": "..."}
 ],
 "notes": [
  {"type": "Access", "name": null, "brand": null, "size_ml": null, "retailer": "Amazon US", "note": "...", "url": "..."}
 ],
 "change_log": [{"date": "YYYY-MM-DD", "text": "New file created. Previous version: GitHub Project-3/Distribution/Prices.xlsx."}]
}
```
Note types: Access, Manual, Method, Scope, Size, Name, Price, Stock, Promo, Availability. Every retailer key must be present in every row. Names, brands and sizes in `promotions` must match `rows` exactly.

## Scripts (write each file verbatim)

### scripts/build_prices.py
```python
"""Build Prices_<date>.xlsx from data.json.

Usage: python build_prices.py data.json Prices_<date>.xlsx
"""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter as L

RETAILERS = ["Brand website", "Amazon US", "Sephora US", "Ulta Beauty US", "Walgreens US",
             "Target US", "Walmart US", "CVS US", "Kroger US", "TikTok Shop US"]
STATUS = {"not listed", "not verified"}
S1, S2, S3, S4, S5 = ("Availability", "Price per ml – regular", "Promotions",
                      "Price per ml – promotional", "Notes")
CUR = "[$$-409]#,##0.00"
BASE = Font(name="Arial", size=10, color="FF000000")
HEAD = Font(name="Arial", size=10, bold=True, color="FF000000")
HFILL = PatternFill("solid", start_color="FFD9E1F2")
GREEN = Font(bold=True, color="FF008000")


def die(msg):
    sys.exit("DATA ERROR: " + msg)


def header(ws, cols, freeze):
    ws.append(cols)
    for c in ws[1]:
        c.font = HEAD
        c.fill = HFILL
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = freeze


def main(src, out):
    d = json.load(open(src, encoding="utf-8"))
    date = d["collection_date"]
    rows = d["rows"]
    keys = set()
    for r in rows:
        k = (r["brand"], r["name"], float(r["size_ml"]))
        if k in keys:
            die(f"duplicate row {k}")
        keys.add(k)
        miss = [x for x in RETAILERS if x not in r["prices"]]
        if miss:
            die(f"{k} missing retailers {miss}")
        for x, v in r["prices"].items():
            if x not in RETAILERS:
                die(f"{k} unknown retailer {x}")
            if not (isinstance(v, (int, float)) or v in STATUS):
                die(f"{k} {x}: bad value {v!r}")
    rows.sort(key=lambda r: (r["brand"], r["name"], float(r["size_ml"])))
    rowof = {(r["brand"], r["name"], float(r["size_ml"])): i for i, r in enumerate(rows, start=2)}
    last = len(rows) + 1
    hdr = ["Name", "Brand", "Size [ml]"] + RETAILERS

    wb = Workbook()
    # Sheet 1
    s1 = wb.active
    s1.title = S1
    header(s1, hdr, "D2")
    for i, r in enumerate(rows, start=2):
        s1.append([r["name"], r["brand"], float(r["size_ml"])] + [r["prices"][x] for x in RETAILERS])
        s1.cell(i, 3).number_format = "0"
        for j in range(4, 14):
            s1.cell(i, j).number_format = CUR
    # Sheet 2
    s2 = wb.create_sheet(S2)
    header(s2, hdr, "D2")
    for i in range(2, last + 1):
        for j in range(1, 4):
            s2.cell(i, j, f"={S1}!{L(j)}{i}")
        s2.cell(i, 3).number_format = "0"
        for j in range(4, 14):
            c = L(j)
            s2.cell(i, j, f"=IF(ISNUMBER({S1}!{c}{i}),{S1}!{c}{i}/ROUND($C{i},0),{S1}!{c}{i})").number_format = "0.0"
    # Sheet 3
    s3 = wb.create_sheet(S3)
    header(s3, ["Name", "Brand", "Size [ml]", "Retailer", "Price [USD]",
                "Promotional price [USD]", "URL", "Notes"], "A2")
    promos = sorted(d.get("promotions", []), key=lambda p: (p["brand"], p["name"], float(p["size_ml"]),
                                                            RETAILERS.index(p["retailer"])))
    seen = set()
    for i, p in enumerate(promos, start=2):
        k = (p["brand"], p["name"], float(p["size_ml"]))
        if k not in rowof:
            die(f"promotion for unknown row {k}")
        key = (k, p["retailer"])
        if key in seen:
            die(f"two promotions for {key}; keep one row (lowest single-unit price), list others in notes")
        seen.add(key)
        reg = next(r for r in rows if (r["brand"], r["name"], float(r["size_ml"])) == k)["prices"][p["retailer"]]
        if not isinstance(reg, (int, float)):
            die(f"promotion for {key} but regular price is {reg!r}")
        ref = f"={S1}!{L(4 + RETAILERS.index(p['retailer']))}{rowof[k]}"
        promo = p["promo"]
        note = p.get("notes", "")
        if isinstance(promo, dict):
            pct = float(promo["pct"])
            val = f"=ROUND(E{i}*(1-{pct}),2)"
            note = f"{round(pct * 100, 2):g}% off. " + note
        else:
            if promo >= reg:
                die(f"{key}: promotional price {promo} not below regular {reg}")
            val = promo
        s3.append([p["name"], p["brand"], k[2], p["retailer"], ref, val, p.get("url", ""), note])
        s3.cell(i, 3).number_format = "0"
        s3.cell(i, 5).number_format = CUR
        s3.cell(i, 6).number_format = CUR
    # Sheet 4
    s4 = wb.create_sheet(S4)
    header(s4, hdr, "D2")
    for i in range(2, last + 1):
        for j in range(1, 4):
            s4.cell(i, j, f"={S1}!{L(j)}{i}")
        s4.cell(i, 3).number_format = "0"
        for j in range(4, 14):
            c = L(j)
            crit = f"{S3}!$A:$A,$A{i},{S3}!$C:$C,$C{i},{S3}!$D:$D,{c}$1"
            s4.cell(i, j, f'=IF(ISNUMBER({S1}!{c}{i}),IF(COUNTIFS({crit})=0,"no promotion",'
                          f'SUMIFS({S3}!$F:$F,{crit})/ROUND($C{i},0)),{S1}!{c}{i})').number_format = "0.0"
    # Sheet 5
    s5 = wb.create_sheet(S5)
    header(s5, ["Type", "Name", "Brand", "Size [ml]", "Retailer", "Note", "URL", "Collection date"], "A2")
    order = ["Access", "Manual", "Method", "Scope", "Size", "Name", "Price", "Stock", "Promo", "Availability"]
    notes = sorted(d.get("notes", []), key=lambda n: (order.index(n["type"]) if n["type"] in order else 99,
                                                      n.get("retailer") or "", n.get("brand") or "", n.get("name") or ""))
    for n in notes:
        s5.append([n["type"], n.get("name"), n.get("brand"), n.get("size_ml"), n.get("retailer"),
                   n["note"], n.get("url"), n.get("date", date)])
    s5.append([])
    s5.append(["Sources (one row per price data point)"])
    s5.cell(s5.max_row, 1).font = HEAD
    for r in rows:
        for x in RETAILERS:
            u = r.get("urls", {}).get(x)
            if u and isinstance(r["prices"][x], (int, float)):
                s5.append(["Source", r["name"], r["brand"], float(r["size_ml"]), x,
                           "Product page (US storefront)." + (" Manually collected by user." if x in r.get("manual", []) else ""),
                           u, date])
    s5.append([])
    s5.append(["Change log"])
    s5.cell(s5.max_row, 1).font = HEAD
    for e in d.get("change_log", []):
        s5.append([e["date"], None, None, None, None, e["text"]])

    # fonts, widths, conditional formatting
    for ws in wb:
        for row in ws.iter_rows(min_row=2):
            for c in row:
                if not c.font.b:
                    c.font = BASE
    for ws in (s1, s2, s4):
        ws.column_dimensions["A"].width = 48
        ws.column_dimensions["B"].width = 15
        for j in range(3, 14):
            ws.column_dimensions[L(j)].width = 13
        ws.conditional_formatting.add(f"D2:M{last}", FormulaRule(formula=["ISNUMBER(D2)"], font=GREEN))
    for col, w in zip("ABCDEFGH", (48, 15, 9, 16, 11, 14, 40, 90)):
        s3.column_dimensions[col].width = w
    for col, w in zip("ABCDEFGH", (12, 40, 15, 9, 16, 100, 50, 14)):
        s5.column_dimensions[col].width = w
    wb.save(out)
    print(f"OK: {len(rows)} rows, {len(promos)} promotions -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

### scripts/compare_prices.py
```python
"""Compare a previous and a new Prices workbook.

Usage: python compare_prices.py OLD.xlsx NEW.xlsx Prices_comparison_<date>.xlsx
Writes a workbook with the same sheets and headers, holding only differing values as
"old → new" ("—" = absent), and prints a JSON summary for the chat write-up.
Formula cells are compared by value: cached values are used when present; otherwise
values are computed with the same rules the formulas encode.
"""
import json, re, sys
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import column_index_from_string

S1, S2, S3, S4, S5 = ("Availability", "Price per ml – regular", "Promotions",
                      "Price per ml – promotional", "Notes")
GRIDS = (S1, S2, S4)
NA = "—"
ARROW = " → "


class Book:
    def __init__(self, path):
        self.f = load_workbook(path)
        self.v = load_workbook(path, data_only=True)

    def sheet(self, name):
        return name in self.f.sheetnames

    def val(self, sheet, row, col):
        c = self.v[sheet].cell(row, col).value
        if c is not None:
            return c
        raw = self.f[sheet].cell(row, col).value
        if not (isinstance(raw, str) and raw.startswith("=")):
            return raw
        return self.evaluate(sheet, row, col, raw)

    def evaluate(self, sheet, row, col, raw):
        m = re.fullmatch(r"='?([^'!]+)'?!\$?([A-Z]+)\$?(\d+)", raw)
        if m:
            return self.val(m[1], int(m[3]), column_index_from_string(m[2]))
        m = re.fullmatch(r"=ROUND\(E(\d+)\*\(1-([\d.]+)\),2\)", raw)
        if m:
            e = self.val(sheet, int(m[1]), 5)
            return round(e * (1 - float(m[2])), 2) if isinstance(e, (int, float)) else None
        if sheet in (S2, S4) and col >= 4:
            hdr = self.f[sheet].cell(1, col).value
            size = self.val(S1, row, 3)
            a = self.val(S1, row, col)
            if not isinstance(a, (int, float)):
                return a
            den = round(size) if "ROUND(" in raw else size
            if sheet == S2:
                return a / den
            name = self.val(S1, row, 1)
            ws = self.f[S3]
            for r in range(2, ws.max_row + 1):
                if (self.val(S3, r, 1) == name and num(self.val(S3, r, 3)) == num(size)
                        and self.val(S3, r, 4) == hdr):
                    p = self.val(S3, r, 6)
                    return p / den if isinstance(p, (int, float)) else p
            return "no promotion"
        return None


def num(x):
    return round(float(x), 1) if isinstance(x, (int, float)) else x


def same(a, b, sheet, col_name):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        tol = 0.0005 if sheet in (S2, S4) else 0.005
        return abs(a - b) < tol
    return (a if a not in ("", None) else None) == (b if b not in ("", None) else None)


def fmt(x, sheet):
    if x is None or x == "":
        return NA
    if isinstance(x, (int, float)):
        return f"{x:.2f}" if sheet not in (S2, S4) else f"{x:.3f}"
    return str(x)


def table(book, sheet, nkey):
    ws = book.f[sheet]
    hdr = [ws.cell(1, j).value for j in range(1, ws.max_column + 1)]
    data = {}
    for r in range(2, ws.max_row + 1):
        vals = [book.val(sheet, r, j) for j in range(1, ws.max_column + 1)]
        if not any(v not in (None, "") for v in vals[:nkey]):
            continue
        key = tuple(num(v) for v in vals[:nkey])
        data[key] = dict(zip(hdr, vals))
    return hdr, data


def main(old_p, new_p, out_p):
    old, new = Book(old_p), Book(new_p)
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    head_font = Font(name="Arial", size=10, bold=True)
    base = Font(name="Arial", size=10)
    hfill = PatternFill("solid", start_color="FFD9E1F2")
    dfill = PatternFill("solid", start_color="FFFFF2CC")
    summary = {"old": old_p, "new": new_p, "sheets": {}}
    specs = [(S1, 3), (S2, 3), (S3, 4), (S4, 3), (S5, 7)]
    for sheet, nkey in specs:
        if not (old.sheet(sheet) and new.sheet(sheet)):
            summary["sheets"][sheet] = {"error": "sheet missing in one file"}
            continue
        ho, do = table(old, sheet, nkey)
        hn, dn = table(new, sheet, nkey)
        if sheet == S5:
            ho, hn = [h for h in ho if h != "Collection date"], [h for h in hn if h != "Collection date"]
        hdr = hn + [h for h in ho if h not in hn]
        ws = wb.create_sheet(sheet)
        ws.append(hdr)
        for c in ws[1]:
            c.font, c.fill = head_font, hfill
            c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "A2" if sheet in (S3, S5) else "D2"
        info = {"added_rows": [], "removed_rows": [], "added_columns": [h for h in hn if h not in ho],
                "removed_columns": [h for h in ho if h not in hn], "changed_cells": []}
        keys = list(dn) + [k for k in do if k not in dn]
        for k in keys:
            a, b = do.get(k), dn.get(k)
            line, diff = [], False
            for j, h in enumerate(hdr):
                if j < nkey:
                    line.append(k[j])
                    continue
                va = a.get(h) if a else None
                vb = b.get(h) if b else None
                if same(va, vb, sheet, h) and a and b and h in ho and h in hn:
                    line.append(None)
                    continue
                if a and b and va in (None, "") and vb in (None, ""):
                    line.append(None)
                    continue
                diff = True
                line.append(fmt(va, sheet) + ARROW + fmt(vb, sheet))
                if a and b:
                    info["changed_cells"].append({"row": [str(x) for x in k], "column": h,
                                                  "old": fmt(va, sheet), "new": fmt(vb, sheet)})
            if a is None:
                info["added_rows"].append([str(x) for x in k])
            elif b is None:
                info["removed_rows"].append([str(x) for x in k])
            if diff or a is None or b is None:
                ws.append(line)
                for j in range(nkey + 1, len(hdr) + 1):
                    if ws.cell(ws.max_row, j).value:
                        ws.cell(ws.max_row, j).fill = dfill
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = base
        widths = {S3: (48, 15, 9, 16, 18, 22, 40, 60), S5: (12, 40, 15, 9, 16, 100, 50)}.get(sheet)
        for j, h in enumerate(hdr, start=1):
            col = ws.cell(1, j).column_letter
            ws.column_dimensions[col].width = (widths[j - 1] if widths and j <= len(widths)
                                               else (48 if j == 1 else 15 if j == 2 else 9 if j == 3 else 20))
        info["rows_with_differences"] = ws.max_row - 1
        summary["sheets"][sheet] = info
    wb.save(out_p)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:4])
```

### scripts/manual_data.py
```python
"""Template for manually collected prices, and merging it back into data.json.

make : python manual_data.py make data.json "Amazon US,TikTok Shop US" Manual_prices_<date>.xlsx
merge: python manual_data.py merge data.json Manual_prices_<date>.xlsx
"""
import json, sys
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

FIELDS = ["regular price [USD]", "promotional price [USD]", "promotion conditions", "listed product name", "URL"]


def make(data_p, platforms, out):
    d = json.load(open(data_p, encoding="utf-8"))
    plats = [p.strip() for p in platforms.split(",") if p.strip()]
    wb = Workbook()
    ws = wb.active
    ws.title = "Manual prices"
    hdr = ["Name", "Brand", "Size [ml]"] + [f"{p} – {f}" for p in plats for f in FIELDS]
    ws.append(hdr)
    for c in ws[1]:
        c.font = Font(name="Arial", size=10, bold=True)
        c.fill = PatternFill("solid", start_color="FFD9E1F2")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in sorted(d["rows"], key=lambda r: (r["brand"], r["name"], float(r["size_ml"]))):
        ws.append([r["name"], r["brand"], float(r["size_ml"])])
    ws.freeze_panes = "D2"
    ws.column_dimensions["A"].width = 48
    for j in range(2, len(hdr) + 1):
        ws.column_dimensions[ws.cell(1, j).column_letter].width = 18
    g = wb.create_sheet("How to fill")
    for line in [
        "Fill one block of 5 columns per platform. US storefront only.",
        "Regular price: non-promotional price in USD (number). Leave empty and type 'not listed' if the product/size is not sold there.",
        "Amazon US: only listings sold by Amazon or the brand's official storefront. Third-party-only = 'not listed' (say so in conditions).",
        "Promotional price: price after a temporary reduction (incl. member/subscription, BOGO per-unit, codes). Leave empty if none.",
        "Promotion conditions: discount type/size, code, end date, minimum purchase, member/subscription, online-only.",
        "Listed product name: only if it differs from the Name column.",
        "A size sold that is not in the list: add a new row with Name, Brand and Size [ml].",
    ]:
        g.append([line])
    g.column_dimensions["A"].width = 140
    wb.save(out)
    print("OK template ->", out)


def merge(data_p, xlsx):
    d = json.load(open(data_p, encoding="utf-8"))
    ws = load_workbook(xlsx, data_only=True)["Manual prices"]
    hdr = [c.value for c in ws[1]]
    plats = []
    for h in hdr[3:]:
        p = h.split(" – ")[0]
        if p not in plats:
            plats.append(p)
    rows = {(r["brand"], r["name"], round(float(r["size_ml"]), 1)): r for r in d["rows"]}
    n = 0
    for vals in ws.iter_rows(min_row=2, values_only=True):
        if not vals[0]:
            continue
        rec = dict(zip(hdr, vals))
        k = (rec["Brand"], rec["Name"], round(float(rec["Size [ml]"]), 1))
        if k not in rows:
            rows[k] = {"brand": k[0], "name": k[1], "size_ml": k[2], "prices": {}, "urls": {}}
            d["rows"].append(rows[k])
            d.setdefault("notes", []).append({"type": "Size", "name": k[1], "brand": k[0], "size_ml": k[2],
                                              "retailer": None, "note": "Size row added from manual collection."})
        r = rows[k]
        for p in plats:
            reg = rec.get(f"{p} – regular price [USD]")
            if reg in (None, ""):
                continue
            if isinstance(reg, str) and reg.strip().lower() == "not listed":
                r["prices"][p] = "not listed"
            else:
                r["prices"][p] = float(reg)
            r.setdefault("manual", []).append(p)
            url = rec.get(f"{p} – URL")
            if url:
                r.setdefault("urls", {})[p] = url
            nm = rec.get(f"{p} – listed product name")
            if nm:
                d.setdefault("notes", []).append({"type": "Name", "name": k[1], "brand": k[0], "size_ml": k[2],
                                                  "retailer": p, "note": f"Retailer name: '{nm}'. Manually collected.", "url": url})
            promo = rec.get(f"{p} – promotional price [USD]")
            cond = rec.get(f"{p} – promotion conditions") or ""
            if promo not in (None, "") and isinstance(r["prices"][p], float):
                d.setdefault("promotions", [])
                d["promotions"] = [x for x in d["promotions"]
                                   if not (x["brand"] == k[0] and x["name"] == k[1]
                                           and round(float(x["size_ml"]), 1) == k[2] and x["retailer"] == p)]
                d["promotions"].append({"brand": k[0], "name": k[1], "size_ml": k[2], "retailer": p,
                                        "promo": float(promo), "url": url or "", "notes": f"{cond} (manually collected)".strip()})
            n += 1
    json.dump(d, open(data_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"OK merged {n} manual entries into {data_p}")


if __name__ == "__main__":
    if sys.argv[1] == "make":
        make(*sys.argv[2:5])
    else:
        merge(*sys.argv[2:4])
```
