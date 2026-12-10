---
name: "website-summary"
description: "Build Brand_Websites_Summary.xlsx comparing the official US websites of five retinol skincare brands, then compare it by meaning with the previous version on GitHub. Requires Claude in Chrome."
---

# Brand websites summary

This skill audits the official US websites of five retinol skincare brands. It produces two files and a chat summary:

1. `Brand_Websites_Summary.xlsx`: the new audit.
2. `Brand_Websites_Comparison.xlsx`: the same layout, with each cell showing "No change", "previous → new" or blank.
3. A concise list of the differences in the chat.

Never upload, commit or push anything to GitHub. The GitHub file is only read.

## Step 0: Tell the user about Chrome, then check it

Start your first reply with this message, in your own words:

> This skill needs the **Claude in Chrome** extension. I'll use it to visit five brand websites and about 30 product pages. I'll pause and ask you if a site needs your approval, cookie consent, a sign-in or a verification step.

Then check that `mcp__claude-in-chrome__*` tools exist (loaded or deferred). If a `chrome-browser` skill is listed, load it first. If the tools are missing or cannot reach the browser, stop. Tell the user to install or open Claude in Chrome and to ask again. Do not substitute WebFetch: search results and review widgets need a real browser.

Set up a task list: one task per brand, then "Build summary", "Compare with GitHub version", "Check and deliver".

## Step 1: Scope

Collection date = today (YYYY-MM-DD). US sites only.

| Brand | Official US site |
|---|---|
| CeraVe | https://www.cerave.com |
| La Roche-Posay | https://www.laroche-posay.us |
| Olay | https://www.olay.com |
| RoC | https://www.rocskincare.com |
| The Ordinary | https://theordinary.com/en-us |

In-scope products (27). Use only these for the Product Detail Pages and Product Reviews sections.

- **CeraVe (3):** Resurfacing Retinol Serum; Skin Renewing Retinol Serum; Skin Renewing Day Cream.
- **La Roche-Posay (2):** Retinol B3 Pure Retinol Serum; Redermic R Retinol Cream.
- **Olay (5):** Regenerist Retinol24 Night Moisturizer; Regenerist Retinol24 MAX Night Moisturizer; Regenerist Retinol Starter Lotion; Retinol24 Night Smoothing Serum; Retinol24 MAX Night Smoothing Serum.
- **RoC (11):** Retinol Correxion Deep Wrinkle Serum; Deep Wrinkle Night Cream; Deep Wrinkle Rich Cream; Deep Wrinkle Filler; Deep Wrinkle Daily Moisturizer SPF 30; Line Smoothing Night Serum Capsules; Line Smoothing Max Hydration Cream; Line Smoothing Triple Serum; Derm Correxion Firming Serum Stick; Derm Correxion Fill + Treat Serum; Derm Correxion Contour Cream.
- **The Ordinary (6):** Retinol 0.2% in Squalane; Retinol 0.3% Emulsion; Retinol 0.5% in Squalane; Retinol 1% in Squalane; Granactive Retinoid 2% Emulsion; Granactive Retinoid 5% in Squalane.

If a product is renamed, discontinued or missing, record the site's name and flag it in the Sources notes. Do not substitute another product.

## Step 2: Access issues: pause and ask

Stop and ask the user (AskUserQuestion, or plain text if unavailable) before continuing when you meet any of these. Say which site, what blocks you and what the options are.

- **Cookie banners:** choose the most privacy-preserving option ("Deny all" / decline non-essential). If content then fails to load, ask before enabling any category, and enable only the category the user approves.
- **Site permission prompts** in the browser: wait for the user's approval.
- **CAPTCHA or bot checks:** never solve them. Ask the user to complete them.
- **Sign-in walls, region redirects, age gates, terms to accept:** ask the user. Never enter credentials.
- **Pages that fail to load after one retry.**

If the user declines, fill the affected cells with "Not found" and add the reason to the Sources notes.

## Step 3: Collect the data

Visit each site yourself. Do not use prior knowledge or earlier versions of the file as a source. For each brand:

1. **Homepage:** content blocks top to bottom; top and promotional banner text (rotating banners: read all slides); navigation menus and sub-menus (open the hamburger menu on narrow layouts).
2. **Navigation pages:** education hub, routine builder or quiz, offers, gift guide, sets/bundles.
3. **Search:** type "retinol" in the site search bar. Count single products and bundles across all result pages. Open each bundle to count its products. Note review elements and badges on result tiles.
4. **Each in-scope product page:** description, ingredients, usage, claims, clinical results, dermatologist quotes, FAQ, offers, tools. Expand collapsed accordions; read hidden accordion text if needed.
5. **Reviews on each in-scope product page:** count, average, recommend %, authenticity labels, summaries, highlighted reviews, sort and filter options, voting, customer media, Q&A.
6. **Purchase benefits:** loyalty page, shipping FAQ or policy, coupon and offers pages.

Reading tips:
- Prefer page text and the accessibility tree over screenshots. Scroll down in steps so lazy content loads.
- Bazaarvoice widgets (`[data-bv-show="reviews"]`, `"rating_summary"`, `"questions"`) render inside a shadow root. Scroll to them, wait about 4 seconds, then read `element.shadowRoot.textContent`.
- Some review sections only load after clicking a "Reviews" tab.
- Some sites load reviews only with specific cookie categories (for example, RoC loads Bazaarvoice only under "Targeting cookies"). Treat this as an access issue (Step 2).
- A brand without a cart (e.g., CeraVe links "Buy online" to retailers) gets "N/A" for purchase-benefit rows.
- Mark seasonal content (Black Friday, holiday, dated offers) with "(seasonal)".

## Step 4: Row specification

Sheet 1 "Website comparison": column A = row label; columns B–F = CeraVe, La Roche-Posay, Olay, RoC, The Ordinary. Keep the rows exactly in this order with these labels. Section rows (marked §) are bold, light grey, and empty in B–F.

| Row label | Content |
|---|---|
| § Website Features | |
| Homepage Layout | Main content blocks on the home page, top to bottom |
| Banners | Text of top and promotional banners |
| Product Sets Tab | Yes/No: a dedicated bundles or sets navigation link (any menu level); link name in brackets |
| Gift Guide Tab | Yes/No; mark (seasonal) if applicable |
| Product Browse Filters | Navigation filters: Category, Ingredient, Skin concern, Skin type, Product line, Routine step, Other |
| Education Tab | Tab name in quotes, then sub-sections, each with a 2–4 word content description |
| Personalized Routine Builder | Tool type (Quiz / AI selfie analysis / Chatbot / combination) with the tool name, or No |
| Offers Tab | Tab name in quotes, then sub-sections, or No |
| § "Retinol" Search Results | |
| Single Product Returned | Number of single products returned (exclude bundles), as a number |
| Bundles Returned | Number of bundles or sets returned, as a number |
| Products per Bundle | Range of products per bundle (e.g., "2–5 products"), or N/A |
| Review Display on Tiles | Review elements on result tiles (Star distribution / Average rating / Review count), or No |
| Tile Tags | Badges on result tiles, each with an example product in brackets, or No |
| § Product Detail Pages | |
| Messaging Emphasis | 2–4 main themes of the product descriptions |
| Detail Level | Detailed / Moderate / Low-to-Moderate / Brief |
| Key Ingredients | Retinoid form and concentration if stated; depth of ingredient explanation |
| Target Users | Skin concerns and skin types listed |
| Usage Guidance | Elements covered: Application, Frequency, Quantity, Routine step, Safety tips, SPF advice |
| Formula Claims | "Free-from", tolerance and certification claims |
| Clinical Claims | Claim type, % or metric, study duration and sample size if stated, or No |
| Dermatologist Quotes | Content type plus format (quote, name, photo, sponsorship tag), or No |
| Product FAQ | Yes/No |
| On-Page Offers | Offers shown on product pages |
| Additional Features | Interactive tools, comparators, AI assistants, other notable elements |
| § Product Reviews | |
| Review Count Range | Min–max across in-scope products (separate standalone products and bundles if both exist) |
| Average Rating Range | Min–max, one decimal place |
| Review Authenticity Signals | Disclosures, incentivized-review labels, verification badges, provider (e.g., Bazaarvoice) |
| AI Review Summary | Yes/No |
| Recommendation Rate | The site's recommend-rate wording as a template in quotes, e.g., "X out of X (X%) reviewers recommend this product", or No |
| Highlighted Reviews | Type shown (e.g., most helpful favorable and critical), or No |
| Sort & Filter Options | Sort options; filter options |
| Helpfulness Review Voting | Yes/No, or the restriction (e.g., "Only on reviews tagged "Verified purchaser"") |
| Customer Images & Videos | Yes/No |
| Q&A Tab | Yes/No |
| § Offers & Perks | |
| Loyalty Program | Name in quotes, then key benefits (points, tiers, member pricing) |
| Free Shipping | Threshold or conditions |
| Coupon Offers | First-order, sign-up, referral and code offers |
| Ongoing Promotions | Sitewide and recurring offers (subscribe & save, bundle discounts, gifts with purchase, BNPL) |

For product-level rows, summarise the pattern across the brand's in-scope products. Put product-specific exceptions in brackets.

Content rules:
- Be concise. Use bullets ("- ") for lists: at most 6 bullets per cell, about 8 words per bullet. Single-value cells take no bullets.
- Put text quoted verbatim from a website in double quotes. Add a short bracketed explanation only if needed.
- Use the same terms across brands for equivalent features.
- Fixed values: "Yes", "No", "N/A" (not applicable), "Not found" (looked for, not located). Never leave a non-section cell blank.
- US English, correct spelling, sentence case, en dashes for ranges.
- Do not infer or estimate. If a value is uncertain, add "(unverified)".

Sheet 2 "Sources": columns Brand | Row label | URL | Collection date (YYYY-MM-DD) | Notes. One row per page used. Notes: login required, region redirect, seasonal, cookie consent given, etc. Use "N/A" for no note.

## Step 5: Build the summary file

Write the collected data to `summary_data.json`:

```json
{
  "collection_date": "YYYY-MM-DD",
  "cells": {"Homepage Layout": ["CeraVe text", "LRP text", "Olay text", "RoC text", "TO text"], "...": []},
  "sources": [["CeraVe", "Homepage Layout", "https://...", "YYYY-MM-DD", "N/A"]]
}
```

Every non-section row label from Step 4 needs exactly 5 values. Save the script in the appendix as `build_summary.py`, then run:

```bash
python3 build_summary.py summary_data.json Brand_Websites_Summary.xlsx
```

The script enforces the layout and formatting (Arial; bold header row and column A; freeze panes at B2; wrapped, top-aligned text; column A width 30, B–F width 40; light grey section rows; no other fills). It stops with an error if a row is missing or a cell is blank; fix the data and rerun.

## Step 6: Get the previous version

The link is fixed. Do not ask the user for another link.

```bash
mkdir -p prev && curl -sSL -o prev/Brand_Websites_Summary_previous.xlsx "https://raw.githubusercontent.com/joanna-wi/joanna-wi.github.io/Project-3/Website/Brand_Websites_Summary.xlsx"
```

(Browser view of the same file: https://github.com/joanna-wi/joanna-wi.github.io/blob/Project-3/Website/Brand_Websites_Summary.xlsx.) If the download fails or the file is not a valid .xlsx, pause and ask the user to attach the previous file.

## Step 7: Compare by meaning

Save the second appendix script as `compare.py`. First extract the cell pairs:

```bash
python3 compare.py pairs prev/Brand_Websites_Summary_previous.xlsx Brand_Websites_Summary.xlsx pairs.json
```

`pairs.json` lists every (row label, brand) cell with its previous and new text. Rows are matched by label; a row whose label is in only one file is matched by position within its section and flagged `"matched_by": "position"`. Mention any such row in the chat summary.

Judge each pair **by meaning, not exact wording**:
- **same:** both convey the same facts, even if the wording, order, case, punctuation or bullet split differ. Example: "Bullet list: 4 items" vs "4-item bullet list" → same.
- **changed:** any fact differs: an added or removed item, feature or offer; a different number, range, percentage, threshold or code; a Yes/No flip; different banner or offer text; a seasonal flag added or removed; "Not found" vs a value.
- Pairs that are empty in both files need no judgment.

Write `judgments.json` as `{"<row label>|<brand>": "same" | "changed"}` for every pair where at least one side is non-empty. Then run:

```bash
python3 compare.py write pairs.json judgments.json Brand_Websites_Comparison.xlsx
```

Comparison cells: blank if both are empty; "No change" if same; otherwise "previous → new" (multi-line values: previous text, a "→" line, then new text; an empty side shows "(blank)"). Section rows stay empty. Layout and formatting match the summary file. The file has the "Website comparison" sheet only; the Sources sheet is not compared.

## Step 8: Check and deliver

Before delivery:
- Every non-section cell in B–F of the summary file is filled.
- Counts and ranges match the pages visited.
- Terminology is consistent across each row.
- `judgments.json` covers every non-empty pair (the script stops otherwise).

Send both files to the user (SendUserFile, or the session's file delivery tool). Then reply concisely:

1. **Differences:** a list grouped by section. One bullet per changed cell: "Brand – Row label: previous → new" in short form. Mark seasonal changes "(seasonal)". Note rows matched by position.
2. **Not found / unverified:** list the cells in the new summary marked "Not found" or "(unverified)".
3. **Access issues:** what was blocked and how it was resolved.
4. End with brief bullets: conflicting information; uncertainty level (low: first-hand from official sites); assumptions made.

## Appendix A: build_summary.py

```python
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

BRANDS = ["CeraVe", "La Roche-Posay", "Olay", "RoC", "The Ordinary"]
SECTION = None
ROWS = [
    ("Website Features", SECTION), "Homepage Layout", "Banners", "Product Sets Tab", "Gift Guide Tab",
    "Product Browse Filters", "Education Tab", "Personalized Routine Builder", "Offers Tab",
    ('"Retinol" Search Results', SECTION), "Single Product Returned", "Bundles Returned",
    "Products per Bundle", "Review Display on Tiles", "Tile Tags",
    ("Product Detail Pages", SECTION), "Messaging Emphasis", "Detail Level", "Key Ingredients",
    "Target Users", "Usage Guidance", "Formula Claims", "Clinical Claims", "Dermatologist Quotes",
    "Product FAQ", "On-Page Offers", "Additional Features",
    ("Product Reviews", SECTION), "Review Count Range", "Average Rating Range",
    "Review Authenticity Signals", "AI Review Summary", "Recommendation Rate", "Highlighted Reviews",
    "Sort & Filter Options", "Helpfulness Review Voting", "Customer Images & Videos", "Q&A Tab",
    ("Offers & Perks", SECTION), "Loyalty Program", "Free Shipping", "Coupon Offers", "Ongoing Promotions",
]
GREY = PatternFill("solid", fgColor="D9D9D9")

def fmt(ws, widths):
    for row in ws.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if c.font is None or c.font.name != "Arial":
                c.font = Font(name="Arial", bold=c.font.b if c.font else False)
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

def write_grid(ws, get_value):
    ws.append(["Row label"] + BRANDS)
    for c in ws[1]:
        c.font = Font(name="Arial", bold=True)
    for item in ROWS:
        if isinstance(item, tuple):
            ws.append([item[0]] + [None] * 5)
            for c in ws[ws.max_row]:
                c.fill = GREY
                c.font = Font(name="Arial", bold=True)
            continue
        vals = [get_value(item, i) for i in range(5)]
        ws.append([item] + vals)
        r = ws.max_row
        ws.cell(r, 1).font = Font(name="Arial", bold=True)
        for i in range(2, 7):
            ws.cell(r, i).font = Font(name="Arial")
    fmt(ws, {"A": 30, **{c: 40 for c in "BCDEF"}})
    ws.freeze_panes = "B2"

def main(data_path, out_path):
    data = json.load(open(data_path, encoding="utf-8"))
    cells = data["cells"]
    errors = []
    for item in ROWS:
        if isinstance(item, tuple):
            continue
        v = cells.get(item)
        if not v or len(v) != 5:
            errors.append(f"{item}: needs 5 values")
        elif any(x is None or str(x).strip() == "" for x in v):
            errors.append(f"{item}: blank cell")
    extra = set(cells) - {r for r in ROWS if not isinstance(r, tuple)}
    if extra:
        errors.append(f"Unknown row labels: {sorted(extra)}")
    if errors:
        sys.exit("ERRORS:\n" + "\n".join(errors))

    def value(label, i):
        x = str(cells[label][i]).strip()
        return int(x) if x.isdigit() else x

    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Website comparison"
    write_grid(ws, value)
    s = wb.create_sheet("Sources")
    s.append(["Brand", "Row label", "URL", "Collection date (YYYY-MM-DD)", "Notes"])
    for row in data.get("sources", []):
        s.append([x if str(x).strip() else "N/A" for x in row])
    for c in s[1]:
        c.font = Font(name="Arial", bold=True)
    fmt(s, {"A": 16, "B": 30, "C": 70, "D": 16, "E": 50})
    s.freeze_panes = "A2"
    wb.save(out_path)
    print("Saved", out_path)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

## Appendix B: compare.py

```python
import json, sys
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, Alignment, PatternFill

BRANDS = ["CeraVe", "La Roche-Posay", "Olay", "RoC", "The Ordinary"]
GREY = PatternFill("solid", fgColor="D9D9D9")

def text(v):
    return "" if v is None else str(v).strip()

def read(path):
    ws = load_workbook(path).worksheets[0]
    header = [text(c.value) for c in ws[1]]
    cols = {b: header.index(b) for b in BRANDS if b in header}
    rows, section = [], None
    for r in ws.iter_rows(min_row=2):
        label = text(r[0].value)
        if not label:
            continue
        vals = {b: text(r[i].value) if i < len(r) else "" for b, i in cols.items()}
        is_section = (r[0].fill is not None and r[0].fill.fgColor is not None
                      and str(r[0].fill.fgColor.rgb).upper().endswith("D9D9D9")
                      and not any(vals.values()))
        if is_section:
            section = label
        rows.append({"label": label, "section": is_section, "group": section, "vals": vals})
    return rows

def pairs(old_path, new_path, out_path):
    old, new = read(old_path), read(new_path)
    old_by_label = {r["label"]: r for r in old}
    def pos_key(rows):
        out, idx, grp = {}, 0, None
        for r in rows:
            if r["section"]:
                grp, idx = r["label"], 0
                continue
            out[(grp, idx)] = r
            idx += 1
        return out
    old_pos = pos_key(old)
    new_pos_index, grp, idx = {}, None, 0
    for r in new:
        if r["section"]:
            grp, idx = r["label"], 0
            continue
        new_pos_index[r["label"]] = (grp, idx)
        idx += 1
    out, used_old = [], set()
    for r in new:
        if r["section"]:
            out.append({"label": r["label"], "section": True})
            continue
        o, how = old_by_label.get(r["label"]), "label"
        if o is None or o["section"]:
            o, how = old_pos.get(new_pos_index[r["label"]]), "position"
            if o is not None and o["label"] in {x["label"] for x in new}:
                o = None
        if o is not None:
            used_old.add(o["label"])
        for b in BRANDS:
            out.append({"label": r["label"], "brand": b,
                        "old": o["vals"].get(b, "") if o else "",
                        "new": r["vals"].get(b, ""),
                        "matched_by": how if o else "none",
                        "old_label": o["label"] if o else None})
    unmatched_old = [r["label"] for r in old if not r["section"] and r["label"] not in used_old]
    json.dump({"pairs": out, "old_rows_not_in_new": unmatched_old},
              open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{sum(1 for p in out if 'brand' in p)} cell pairs; old rows not in new: {unmatched_old}")

def write(pairs_path, judgments_path, out_path):
    data = json.load(open(pairs_path, encoding="utf-8"))
    judg = json.load(open(judgments_path, encoding="utf-8"))
    missing = [f"{p['label']}|{p['brand']}" for p in data["pairs"]
               if "brand" in p and (p["old"] or p["new"]) and f"{p['label']}|{p['brand']}" not in judg]
    bad = [k for k, v in judg.items() if v not in ("same", "changed")]
    if missing or bad:
        sys.exit(f"Missing judgments: {missing}\nInvalid values: {bad}")
    wb = Workbook()
    ws = wb.active
    ws.title = "Website comparison"
    ws.append(["Row label"] + BRANDS)
    for c in ws[1]:
        c.font = Font(name="Arial", bold=True)
    grid, order = {}, []
    for p in data["pairs"]:
        if p.get("section"):
            order.append((p["label"], True))
            continue
        if p["label"] not in grid:
            grid[p["label"]] = {}
            order.append((p["label"], False))
        k = f"{p['label']}|{p['brand']}"
        if not p["old"] and not p["new"]:
            cell = None
        elif judg[k] == "same":
            cell = "No change"
        else:
            o, n = p["old"] or "(blank)", p["new"] or "(blank)"
            cell = f"{o}\n→\n{n}" if ("\n" in o or "\n" in n) else f"{o} → {n}"
        grid[p["label"]][p["brand"]] = cell
    for label, is_section in order:
        if is_section:
            ws.append([label] + [None] * 5)
            for c in ws[ws.max_row]:
                c.fill = GREY
                c.font = Font(name="Arial", bold=True)
        else:
            ws.append([label] + [grid[label].get(b) for b in BRANDS])
            ws.cell(ws.max_row, 1).font = Font(name="Arial", bold=True)
            for i in range(2, 7):
                ws.cell(ws.max_row, i).font = Font(name="Arial")
    for row in ws.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 30
    for col in "BCDEF":
        ws.column_dimensions[col].width = 40
    ws.freeze_panes = "B2"
    wb.save(out_path)
    print("Saved", out_path)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "pairs":
        pairs(sys.argv[2], sys.argv[3], sys.argv[4])
    elif mode == "write":
        write(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        sys.exit("Usage: compare.py pairs OLD NEW OUT.json | compare.py write PAIRS.json JUDGMENTS.json OUT.xlsx")
```